# State and workflows

Read this before you add a state or a multi-step process to a model, or record what happened to it.

## Pick the structure for the state

- One value from a fixed set, such as `pending`, `paid`, or `shipped`: an enum backed by a string column.
- Who set the state and when: a state record, a `has_one` with its own `created_at` and author.
- Booleans that can't all be true at once: an enum, since the booleans allow states the domain doesn't have.
- A moment that matters, such as when a user read something: a timestamp column like `read_at`, which also answers "is it read?".

```ruby
class Order < ApplicationRecord
  enum :status, { pending: "pending", paid: "paid", shipped: "shipped" }, validate: true
  has_one :cancellation, dependent: :destroy

  scope :cancelled, -> { joins(:cancellation) }
  scope :open, -> { where.missing(:cancellation) }
end

class Cancellation < ApplicationRecord
  belongs_to :order
  belongs_to :user
end
```

Store enum values as strings, so a row in `psql` reads the same as the code and a reorder can't change the meaning of stored data.

## Transitions are model methods

Each transition from one state to the next is a method named for the domain event, and it raises when the transition isn't allowed from the current state.

```ruby
class Order < ApplicationRecord
  class InvalidTransition < StandardError; end

  TRANSITIONS = { pay!: %w[pending], ship!: %w[paid] }.freeze

  def pay!(by:)
    transition!(:pay!) do
      update!(status: :paid, paid_at: Time.current)
      events.create!(action: "paid", user: by)
    end
  end

  private
    def transition!(name)
      raise InvalidTransition, "#{name} from #{status}" unless TRANSITIONS.fetch(name).include?(status)
      transaction { yield }
    end
end
```

- Put the allowed transitions in one table, as above. A reader then sees the whole machine in one place.
- Do every write of a transition in one transaction. A failed step then leaves the state as it was.
- Let `InvalidTransition` raise. Whether a client that asks for a transition it can't make gets a 409 or a 422 is the person's call.
- Build the first state in the method that creates the record, or with a column default. Don't add a `before_create` that picks it from other records.
- Create the default child records in the method that creates the parent, inside its transaction, as in `Board.create_with_starter_cards!`. Leave out an `after_create_commit` that writes other tables.

## Events record what happened

When the history of a record matters, write an event row for each transition, in the same transaction as the transition.

```ruby
class Event < ApplicationRecord
  belongs_to :eventable, polymorphic: true
  belongs_to :user

  store_accessor :details, :from_status, :to_status

  def action
    super.inquiry
  end
end
```

- `action.inquiry` returns an `ActiveSupport::StringInquirer`, so callers write `event.action.paid?` with no `case` and no `method_missing`.
- `store_accessor` reads and writes keys of the `details` `jsonb` column as attributes. Use it for details the app returns with the event and never filters on.
- Query the history with scopes, such as `events.where(action: "paid").order(:created_at)`.

## Time-based state without a schedule

When a state expires or resets with time, check it when the record is used, not from a recurring job.

```ruby
class Allowance < ApplicationRecord
  class Depleted < StandardError; end

  def spend!(amount)
    with_lock do
      reset if reset_at.before?(Time.current)
      raise Depleted if used + amount > limit
      update!(used: used + amount)
    end
  end

  private
    def reset
      update!(used: 0, reset_at: 1.week.from_now)
    end
end
```

The record is right whenever it's read, and the app doesn't need a scheduler. A recurring job fits only when something must happen with no request at all, such as a reminder email. When the app has no scheduler yet, read [rails-jobs.md](rails-jobs.md) before you add one.

## Derived state

Read a state from the associations when that's one cheap query, as in `def closed? = closure.present?`. Store it in a column, updated in the same transaction as the write, when a list sorts or filters on it. Read [rails-caching.md](rails-caching.md) for computing at write time.

## Testing a workflow

- Test each allowed transition for the new state and its event row, plus any job it enqueues.
- Test one disallowed transition per state with `assert_raises(Order::InvalidTransition)`.
- Test time-based state with `travel_to` on both sides of the boundary.
