# Caching

Read this before you cache a response or a computed value, or add a counter cache or a `touch:` to an association.

## The cache store

Check what each file in `config/environments/` sets. A new app uses `:memory_store` in development, and `:null_store` in tests, which doesn't store anything. When production doesn't set a `cache_store`, Rails uses its default, a `:file_store` in `tmp/cache/` on each machine. A value cached on one server then isn't there on the next, and `rate_limit` counts in the same store. Ask the person before you pick a shared store.

With `:null_store` in tests, a test can't show that a cached value is served. Test the value the method computes, and test HTTP caching through the 304 response.

## HTTP caching with ETags

A `GET` that returns the same JSON until a record changes can answer 304 Not Modified with no body. The client sends back the `ETag` it got last time in `If-None-Match`, and Rails compares.

```ruby
def show
  @order = Current.user.orders.find(params[:id])
  render json: @order.summary if stale?(@order)
end

def index
  board = Current.user.board
  cards = board.cards.recent
  render json: cards.map(&:summary) if stale?(etag: [board, cards])
end
```

- `stale?(record)` builds the ETag from the record's `cache_key_with_version`, which includes `updated_at`. It returns `false` and sets the 304 when the client's copy is current.
- `fresh_when` sets the ETag and lets the action render its view when the copy is stale. Don't use it in an action that renders JSON. With no view to render, the reply to a stale copy is an empty 204 in an API-only app, and a `render` after `fresh_when` raises `DoubleRenderError` when the copy is current.
- Pass every record the JSON depends on into the ETag. A field missing from it serves an old reply after that field changes.
- An ETag computed from user-scoped records already differs per user. Add `Current.user` to the array when the reply depends on the user in a way the records don't show.
- Use `expires_in 30.seconds, public: true` only for a reply that is the same for every client.

## Touch chains

`touch: true` on a `belongs_to` updates the parent's `updated_at` when the child changes, so the parent's ETag and cache key change too.

```ruby
class Comment < ApplicationRecord
  belongs_to :card, touch: true
end

class Card < ApplicationRecord
  belongs_to :board, touch: true
end
```

A new comment changes the card's `updated_at`, then the board's, and every ETag built from either. Prefer a touch chain over a cache key that lists records from several tables.

To bump many rows at once with no callbacks, use `cards.touch_all` or `cards.update_all(updated_at: Time.current)`.

## Counter caches

Keep a count in a column when a list renders it for every row.

```ruby
class Comment < ApplicationRecord
  belongs_to :card, counter_cache: true
end

# migration
add_column :cards, :comments_count, :integer, null: false, default: 0
```

Rails updates `comments_count` on create and destroy. Backfill an existing table with `Card.reset_counters(card.id, :comments)` for each card, and read `card.comments_count`, never `card.comments.count`, in the JSON.

## Low-level caching

Cache an expensive computed value with `Rails.cache.fetch`, keyed on the records it depends on.

```ruby
class Board < ApplicationRecord
  def priority_breakdown
    Rails.cache.fetch([self, "priority_breakdown"]) do
      cards.group(:priority).count
    end
  end
end
```

- Key the entry on the record itself, which expands to its `cache_key_with_version`. A change to the record, or a touch from a child, then gives a new key, and you don't delete entries by hand.
- Add `expires_in:` only for a value that changes with no write in the app, such as a rate from an external service.
- Cache values, such as hashes, numbers, and IDs. Don't cache Active Record objects or relations.

## Compute at write time

When a read is slow because it sorts, merges, or totals rows on every request, store the result when the data is written. A count, a sort key, or a summary updated in the same transaction as the write makes the read a plain query that can paginate. Read [rails-database.md](rails-database.md) for the column patterns.

## Memoize the hot path

Within one request, memoize a method that runs many queries and gets called many times, as in `@summary ||= ...`. [ruby-idioms.md](ruby-idioms.md) gives the rules for memoizing, including a value that can be `nil` or `false`.
