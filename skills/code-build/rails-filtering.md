# Filtering and pagination

Read this before you add query parameters, such as filters, sorting, or a page cursor, to an index endpoint.

## Filter state goes in the query string

Put every filter a request needs into its query string, as in `GET /cards?priority=high&tag_ids[]=3&before=812`. With nothing kept on the server between requests, the client can repeat or cache any request as it is.

Read the filter keys with `params.permit`, not `params.expect`. Every filter key is optional, and `params.expect` raises `ParameterMissing` when a key it names is absent.

```ruby
class CardsController < ApplicationController
  def index
    filter = Card::Filter.new(Current.user, params.permit(:priority, :term, :before, tag_ids: []))

    if filter.valid?
      render json: { cards: filter.cards.map(&:summary), next_cursor: filter.next_cursor }
    else
      render json: { errors: filter.errors }, status: :unprocessable_entity
    end
  end
end
```

`params.permit` drops the keys outside the list. The filter object checks the values, so the controller doesn't.

## A filter object composes scopes

Put the filter in a plain Ruby object named for what it filters, such as `Card::Filter`, in `app/models`. It validates the permitted params, then builds one relation for the user from the model's scopes.

```ruby
class Card::Filter
  include ActiveModel::Model

  PAGE_SIZE = 50

  attr_reader :user, :priority, :term, :before, :tag_ids

  validates :priority, inclusion: { in: Card.priorities.keys }, allow_nil: true
  validates :before, numericality: { only_integer: true, greater_than: 0 }, allow_nil: true

  def initialize(user, params)
    @user = user
    @priority, @term, @before, @tag_ids = params.values_at(:priority, :term, :before, :tag_ids)
  end

  def cards
    page.first(PAGE_SIZE)
  end

  def next_cursor
    cards.last.id if page.size > PAGE_SIZE
  end

  private
    def page
      @page ||= begin
        result = user.cards.with_details.order(id: :desc)
        result = result.where(priority: priority) if priority
        result = result.tagged_with(tag_ids) if tag_ids
        result = result.matching(term) if term
        result = result.where("cards.id < ?", before) if before
        result.limit(PAGE_SIZE + 1).to_a
      end
    end
end
```

- Each `if` adds one scope only when the client sent that filter. The relation runs one query, when `to_a` loads it.
- Load one row more than the page holds. The extra row shows that another page follows, even when the last page is exactly full.
- Memoize the result with `@page ||=`, since `cards` and `next_cursor` both read it in one request.
- Start from `user.cards`, so the filter can't return another user's rows whatever the params say.
- Validate the raw strings with `ActiveModel` validations. Don't declare the keys with `ActiveModel::Attributes` and an `:integer` type, which turns `"abc"` into `0` and passes.
- Put each condition in a scope on the model, named for the domain, such as `tagged_with` or `matching`. The filter object only picks which scopes apply.
- Add `distinct` at the end when a scope joins a `has_many` and can repeat a row.
- Use `reduce` when one key has many values that each add a condition, as in `terms.reduce(result) { |r, term| r.matching(term) }`.

## Paginate with a cursor

Return a page of rows and the cursor for the next one. The client sends that cursor back as `before`.

- Order by a unique column, such as `id`, or by `[created_at, id]` when the list sorts by time. An order on a column that repeats skips or repeats rows across pages.
- Filter with `where("id < ?", before)` and `limit`, not `offset`. An offset re-reads every skipped row, and a row inserted between two requests shifts the next page.
- Return `next_cursor: nil` on the last page. The client stops there.
- Index the cursor column together with the columns the filter compares with `=`, as in `[user_id, id]`.

Add a pagination gem only when the person asks for page numbers or totals.

## Sorting

Accept a sort key from a fixed list, and map each key to a scope.

```ruby
SORTS = { "newest" => :recent, "name" => :alphabetically }.freeze

validates :sort, inclusion: { in: SORTS.keys }, allow_nil: true

def sorted(result)
  result.public_send(SORTS.fetch(sort || "newest"))
end
```

Never pass a sort column from the params into `order`. The fixed list is what keeps the column name out of the SQL.

## Testing filters

Test the filter object in a model test, with fixtures, one condition per test.

```ruby
class Card::FilterTest < ActiveSupport::TestCase
  test "filters by priority" do
    filter = Card::Filter.new(users(:ada), { priority: "high" })

    assert_equal [cards(:urgent)], filter.cards
  end

  test "never returns another user's cards" do
    filter = Card::Filter.new(users(:ada), { term: cards(:bobs_card).title })

    assert_empty filter.cards
  end

  test "rejects a cursor that isn't a number" do
    assert_not Card::Filter.new(users(:ada), { before: "abc" }).valid?
  end
end
```

- Assert on the rows that come back, not on the SQL.
- Test the user boundary once per filter object.
- Test the last page and the page before it, so `next_cursor` is checked at both ends.
- Write one integration test per endpoint that sends real query params and checks the JSON keys, including the 422 for a bad value.
