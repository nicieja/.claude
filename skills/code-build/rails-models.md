# Models

Read this before you add a model or a callback, or a new state or a plain Ruby object.

## Methods named for the domain

A model stores its data and defines the rules about that data. Call each method by what happens in the domain, and let it do the whole job in one transaction.

```ruby
class Card < ApplicationRecord
  belongs_to :board
  has_many :comments, dependent: :destroy
  has_one :pin, dependent: :destroy

  def pin!(by:)
    create_pin!(user: by)
  end

  def unpin
    pin.destroy!
  end

  def pinned?
    pin.present?
  end
end
```

A command takes a name that differs from the association's reader, such as `pin!` beside `pin`. A method named `pin` would replace the reader that `has_one :pin` defines, and `unpin` and `pinned?` would then call the command. `unpin` calls `pin.destroy!` with no `&.`. A caller that unpins a card with no pin has a bug, and the `NoMethodError` points at it.

## Names and the public surface

- Use positive names: `active` over `not_archived`, `visible` over `not_hidden`.
- Call a method by what it returns. `comments` returns comments, and `create_mentions` creates them and returns nothing a caller should use, where `collect_mentions` would promise an array.
- Use one word for one concept in the model, the JSON, and the docs. `~/.claude/skills/idea-primitive/design-guide.md` gives the naming rules.
- Make a method public only when a caller outside the class uses it. A narrow public surface tells the reader what the class is for.
- When one argument is passed down through three or more methods, it's often a missing object. Give that concept a model or a plain Ruby object of its own.

## Validations

Validate what a client can get wrong, and back each rule with a database constraint.

```ruby
class Comment < ApplicationRecord
  belongs_to :card
  belongs_to :author, class_name: "User"

  validates :body, presence: true, length: { maximum: 2_000 }
end
```

- A validation gives the client a readable message. The constraint keeps a bug or a race from writing a bad row anyway.
- Use `on: :create` or a custom context when a rule applies to one step only.
- Use `create!` and `update!` in model methods. A failed bang call inside a `transaction` rolls the whole method back.

## State

Read [rails-workflows.md](rails-workflows.md) before you add a state to a model, whether it's an enum or a state record or a timestamp like `read_at`.

## Scopes

Call a scope by the domain question it answers.

```ruby
scope :open, -> { where.missing(:cancellation) }
scope :recent, -> { order(created_at: :desc) }
scope :by, ->(user) { where(author: user) }
scope :with_details, -> { includes(:author, :comments) }
```

Chain scopes in the controller or the model method, and add a `with_details` style preload scope where a list action would otherwise run one query per row.

## Concerns

Put a concern in `app/models/concerns` when two or more models share the same associations, scopes, and methods.

```ruby
module Pinnable
  extend ActiveSupport::Concern

  included do
    has_one :pin, as: :pinnable, dependent: :destroy
    scope :pinned, -> { joins(:pin) }
  end

  def pinned?
    pin.present?
  end
end
```

Name it for the capability, such as `Pinnable` or `Commentable`. Don't split one model into concerns to shorten its file.

A concern adds public behavior that callers use, such as `pinned?`. Keep private helpers in the class that calls them, and don't make a concern that contains only private methods.

## Callbacks

A callback may set the model's own derived data. Everything else goes in the method that the controller calls.

```ruby
class User < ApplicationRecord
  normalizes :email, with: ->(email) { email.strip.downcase }
  before_create { self.handle ||= email.split("@").first }
end
```

`normalizes` cleans a value on assignment, before validation, and also on the arguments of `find_by(email:)`. Prefer it to a `before_validation` callback.

Write a side effect into the domain method, where the reader sees it:

```ruby
def ship!
  transaction do
    update!(status: :shipped)
    shipments.create!(address: shipping_address)
  end
  send_receipt_later(to: user)
end
```

Leave out an `after_save` that touches other records, a job queue, or an HTTP service. It runs on every save, fixtures and console edits included, and the reader of the controller can't see it.

## Plain Ruby objects

When a piece of logic doesn't belong to one record, give it a class in `app/models` named for a domain noun.

```ruby
class Invoice::Total
  def initialize(order)
    @order = order
  end

  def cents
    @order.line_items.sum(&:subtotal_cents) - discount_cents
  end

  private
    def discount_cents
      @order.coupon ? @order.coupon.amount_cents : 0
    end
end
```

- Name it for the thing, such as `Invoice::Total` or `Board::Summary`, and its methods for what they return or do.
- Don't write `OrderCreator#call`, `CancelOrderService`, or `*Interactor` classes. The operation belongs on the model as `Order#cancel`.
- Don't add form objects, decorators, presenters, or a policy gem. Use `params.expect` with validations, a method that returns the JSON hash, and a predicate on the model.

## Gems

Before you add a gem, check whether Rails already does the job. Add one when the code it replaces would be large and hard to get right, such as a payment SDK.
