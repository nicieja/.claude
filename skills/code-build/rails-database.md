# Database and migrations

Read this before you write a migration. The examples are for Postgres, and `db/schema.rb` is the record of the current schema.

## Constraints

Every rule the model validates also appears in the schema. Then a bug, a race, or a console edit can't write a bad row.

```ruby
class CreateComments < ActiveRecord::Migration[8.1]
  def change
    create_table :comments do |t|
      t.references :card, null: false, foreign_key: true
      t.references :author, null: false, foreign_key: { to_table: :users }
      t.text :body, null: false
      t.timestamps
    end
  end
end
```

- `null: false` on every column the model requires, and on every `belongs_to` that isn't `optional: true`.
- A foreign key on every reference. `t.references` adds the index for you.
- A unique index under every `validates uniqueness`, with the same scope.
- A check constraint for a range the model validates, such as `t.check_constraint "total_cents >= 0"`.
- A rule no client request can break, such as a unique code the app generates, needs only the constraint. Add the validation too when a client can send the bad value and needs a readable message.

```ruby
add_index :memberships, %i[board_id user_id], unique: true
```

## Indexes

Index every column that a `where`, `order`, or `join` uses on a table that grows.

- A composite index lists the columns compared with `=` first and the sort column last, as in `%i[board_id created_at]`.
- A composite index serves queries on its leading columns, so `[board_id, created_at]` also covers `where(board_id:)` alone.
- Use a partial index when the query always includes the same condition, such as the open rows only.

```ruby
add_index :orders, :user_id, where: "status = 'pending'", name: "index_orders_pending_by_user"
add_index :pins, %i[pinnable_type pinnable_id], unique: true
```

Check a slow query with `EXPLAIN ANALYZE` in `bin/rails dbconsole` before you add an index for it.

## Columns

- Store money as integer cents, with the currency in its own column when there's more than one.
- Store times as `datetime`, which Rails maps to `timestamp` in UTC.
- Store an enum as a `string` column with `null: false` and a default.
- Use `jsonb` only for data the app stores and returns whole, such as a client's settings blob. A field that a query filters, sorts, or joins on gets its own column.
- Call a boolean by the fact it records, as in `archived`, and give it `null: false, default: false`. Before you add a second boolean to a table, read [rails-workflows.md](rails-workflows.md).

## Values computed at write time

When an endpoint sorts, pages, or totals across rows on every read, store the value on write instead, in the same transaction.

- Store a count per row in a counter cache, as [rails-caching.md](rails-caching.md) shows.
- Store a sort key or a summary in a column that the domain method updates when the inputs change.
- Store one list of several kinds of records, such as comments and system events in one feed, as a delegated type. The list is then one table you can order and paginate.

```ruby
class Entry < ApplicationRecord
  belongs_to :card, touch: true
  delegated_type :entryable, types: %w[Comment Event], dependent: :destroy
end

module Entryable
  extend ActiveSupport::Concern

  included do
    has_one :entry, as: :entryable, touch: true
  end
end
```

`card.entries.order(:created_at).limit(20)` then pages the feed with one query, and `entry.comment?` and `entry.comment` come from `delegated_type`. Merging and sorting two arrays in Ruby can't paginate.

## Flexible attributes

Use `store_accessor` for the keys of a `jsonb` column that the app reads and writes as attributes.

```ruby
class User::Settings < ApplicationRecord
  store_accessor :preferences, :language, :theme

  validates :language, inclusion: { in: %w[en de ja] }
end
```

The keys get readers, writers, dirty tracking, and validations. A key that a query filters on moves to its own column.

## Migrations

Write each migration so `bin/rails db:rollback` undoes it.

- Use `change` with reversible methods, such as `create_table`, `add_column`, `add_index`, and `add_reference`.
- Give `remove_column` its type, as in `remove_column :cards, :legacy_code, :string`, so it can reverse.
- Write `up` and `down` when a step has no automatic reverse, such as a data backfill.
- Keep a data backfill out of model classes. The model may change after the migration is written, so use SQL or a small class defined inside the migration.

```ruby
class AddStatusToOrders < ActiveRecord::Migration[8.1]
  def up
    add_column :orders, :status, :string, null: false, default: "pending"
    execute "UPDATE orders SET status = 'paid' WHERE paid_at IS NOT NULL"
  end

  def down
    remove_column :orders, :status
  end
end
```

Run `bin/rails db:migrate` and commit the changed `db/schema.rb` with the migration.

## Deleting

Delete a record with `destroy!`, and set `dependent:` on each `has_many` and `has_one` so its children go too. Don't add a `deleted_at` column unless a feature reads the deleted rows.

## Queries

- Use `includes` or a preload scope in a list action, so the response doesn't run one query per row.
- Use `where.missing(:association)` and `where.associated(:association)` for the rows with or without a child.
- Use `find_each` to walk a large table in batches.
- Use `pluck(:name)` to read columns, not `map(&:name)`, which loads every record first.
- Use `update_all` for a bulk change that doesn't need callbacks or validations, such as bumping timestamps.
- Pass values with placeholders or a hash, as in `where(board_id: id)` or `where("total_cents > ?", min)`. Never interpolate a value into SQL.
