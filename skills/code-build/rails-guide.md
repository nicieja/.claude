# Rails

Read this before you write or review Rails code, with [ruby-idioms.md](ruby-idioms.md) for the Ruby in it. Write plain Rails. Put the domain logic in models, leave controllers to find, call, and render, enforce constraints in the database, and give every action a resource. Use what Rails provides before you add a gem or a new kind of object.

## Where this applies

**The app comes first.** Its own skills, docs, linter, and existing patterns win, and these files decide only what they leave open. An app that has policies, service objects, decorators, or RSpec keeps them, even though the rules below pick something else.

**JSON and HTML.** The examples answer in JSON and authenticate each request by a bearer token. An action that renders HTML follows the same rules, and ends in a redirect or a view. The app's own sign-in takes the place of the token.

**Versions.** The examples are for Rails 8.1 on Postgres. Check `Gemfile.lock` before you use one of these:

| Needs | For |
| --- | --- |
| Rails 7.0 | `enum :status, { ... }` with the name as an argument, `where.associated`, and `excluding` on a relation |
| Rails 7.1 | `normalizes`, `generates_token_for`, `enum` with `validate: true`, `perform_all_later`, and `wait: :polynomially_longer` |
| Rails 7.2 | `rate_limit` and `enqueue_after_transaction_commit` |
| Rails 8.0 | `params.expect`. Older apps use `params.require(:order).permit(...)` |
| Rails 8.1 | `ActiveJob::Continuable` and `deliver_all_later` |

## Crash, don't fall back

A bug raises, and the stack trace says where. Check what comes in at the boundary, the request params and the responses of external APIs, and trust the values inside.

- Use `create!`, `update!`, `save!`, `destroy!`, and `find_by!` wherever a failure means a bug.
- Leave out `rescue` that returns a default, `rescue_from` that turns a bug into a 4xx, and `&.` chains that skip a `nil` no caller can produce.
- Return a value or raise. Don't return a result object for a failure that is a bug.
- Rails already maps `RecordNotFound` to 404, `RecordInvalid` to 422, and `ParameterMissing` to 400, so you don't rescue them to get those statuses.
- When the client can send invalid data and needs the messages, call `save` and render `errors` with `:unprocessable_entity`. That branch is the boundary, and it's the only place a non-bang call belongs.

## Add a layer only when it explains something

Each method, class, and concern costs the reader a jump, so it has to say something the code can't say alone.

- Inline a method or class that only passes a call through. A one-line wrapper whose name adds nothing to the call it wraps is noise.
- Extract a class when a concept is real, such as an argument passed down through three methods, not when a file feels long.
- Prefer an explicit `case` or a method per type over `method_missing`, `send` with built names, or a new method on a core class.
- Write the plain Rails version first, and add a gem or a new kind of object only when that version hurts.

## Controllers

An action finds or builds one object, calls one model method, and renders. Domain decisions live on the model.

```ruby
class Orders::CancellationsController < ApplicationController
  before_action :set_order

  def create
    @order.cancel(by: Current.user)
    render json: @order.as_json(only: %i[id status])
  end

  private
    def set_order
      @order = Current.user.orders.find(params[:order_id])
    end
end
```

- Scope each lookup through the signed-in user, as in `Current.user.orders.find`, so a request for another user's record returns 404.
- Read request shape with `params.expect(order: [:note, { item_ids: [] }])`. Rails parses the JSON body into `params`, so never parse `request.raw_post` by hand.
- Render JSON with explicit fields, through `as_json(only:)` or a model method. `render json: record` sends every column, the private ones included.
- Answer a write with no body with `head :no_content`.
- Check permission with a predicate on the model and `head :forbidden`, with no policy gem.

Read [rails-controllers-and-routing.md](rails-controllers-and-routing.md) before you add a controller, a route, authentication, or rate limiting.

## Routing

Map every action to one of the seven REST actions on a resource, and when an action doesn't fit, make it a new resource with its own controller.

```ruby
resources :orders do
  scope module: :orders do
    resource :cancellation, only: %i[create destroy]
    resources :comments, only: %i[index create]
  end
end
```

Write `resource :cancellation`, never `post :cancel, on: :member`.

## Models

Put the domain logic on the model, as methods named for what the domain does.

```ruby
class Order < ApplicationRecord
  belongs_to :user
  has_one :cancellation, dependent: :destroy

  enum :status, { pending: "pending", paid: "paid", shipped: "shipped" }, validate: true
  scope :open, -> { where.missing(:cancellation) }

  validates :total_cents, numericality: { greater_than_or_equal_to: 0 }

  def cancel(by:)
    create_cancellation!(user: by)
  end
end
```

- Name scopes and methods for the domain and in positive words (`open`, `overdue`, `active`), not for the SQL (`without_cancellation`) or a negation (`not_archived`).
- Keep the public surface narrow: make a method public only when a caller outside the class uses it.
- Put a concern in `app/models/concerns` only when two or more models share public behavior.
- Define a plain Ruby object in `app/models`, named for a domain noun such as `Invoice::Total`, with methods named for what it does. Write no `*Service` class with a `call` method, and no form objects, decorators, or policy gems.
- Use a callback only for the model's own derived data, such as a normalized field. Side effects on other records, jobs, and HTTP calls go in the model method that the controller calls.

Read [rails-models.md](rails-models.md) before you add a model or a callback, or a plain Ruby object.

## Database

The database enforces what the model validates.

- Pair each `validates presence` with `null: false`, each `validates uniqueness` with a unique index, and each `belongs_to` with a foreign key.
- Index every foreign key and every column a query filters or sorts on. Use a partial index when the query has a fixed `where`.
- Use `jsonb` only for data the app stores and returns whole. A field that a query filters on gets its own column.
- Write migrations that reverse, with `change` or an explicit `up` and `down`.

Read [rails-database.md](rails-database.md) before you write a migration.

## Tests

Test with Minitest and fixtures, through the HTTP API.

- Write an `ActionDispatch::IntegrationTest` that sends the request the client sends and asserts on the status and the JSON.
- Write a model test for a domain rule with branches that the API test would cover only one at a time.
- Load data from fixtures in `test/fixtures/*.yml`, with no factory gem.
- Replace an external HTTP service with a fake at the boundary, and never call the real service from a test.

Read [rails-testing.md](rails-testing.md) before you write a test.

## State and workflows

Model state as an enum, a state record (a `has_one` with its own timestamps and author), or a timestamp like `read_at`, never as a set of booleans. Each transition between states is a model method that raises when the transition isn't allowed.

Read [rails-workflows.md](rails-workflows.md) before you add a state or a multi-step process.

## Jobs

Check which queue adapter `config/` sets. With none, jobs run on the `:async` adapter inside the web process, and a restart drops the jobs that haven't run. Picking a durable backend is the person's call.

- A job calls one model method, and the model pairs `do_thing` with `do_thing_later`.
- Pass records and the user as arguments, since `Current` is empty in a job.
- Enqueue after the transaction commits, and write the method so a second run reaches the same end state.
- Whether a failure retries, degrades, alerts, or drops is the person's call. Show `retry_on` and `discard_on` as the options, and don't add either on your own.

Read [rails-jobs.md](rails-jobs.md) before you add a job or change how one retries.

## Email

Give each model that sends email its own mailer with parameterized actions, a text template, and a preview, and send with `deliver_later` from the domain method after the commit. Check that production has a mail service configured, and ask which one to use when it doesn't.

Read [rails-email.md](rails-email.md) before you add a mailer or change how mail goes out.

## Notifications

An in-app notification is a `Notification` row per user with a `read_at` timestamp, created by the domain method in its transaction, and read through an index endpoint.

Read [rails-notifications.md](rails-notifications.md) before you add a notification or a digest email.

## Filtering and pagination

An index endpoint reads its optional filter keys with `params.permit` and passes them to a filter object in `app/models`. The filter object validates them and composes scopes, and it pages with a cursor instead of an offset.

Read [rails-filtering.md](rails-filtering.md) before you add query parameters to an endpoint.

## Caching

Answer a `GET` with `stale?` around the JSON, or `fresh_when` before a view, so an unchanged reply is a 304, chain `touch: true` from child to parent, and keep counts in counter caches. Compute a value at write time when a read would sort or total rows every time.

Read [rails-caching.md](rails-caching.md) before you cache a response or a value.

## Security and configuration

- Permit params with `params.expect`, and never pass `params` straight into `create` or `update`.
- Put values in SQL with placeholders, as in `where("total_cents > ?", min)`, and never interpolate them into the string.
- Read a required setting with `ENV.fetch("PAYMENTS_URL")` so the app fails at boot when it's missing. Keep secrets in `config/credentials.yml.enc` or the environment, and out of the repo.
- Limit the rate of sign-in and costly endpoints with `rate_limit to: 10, within: 1.minute, only: :create`.
- When the app runs Brakeman, fix each warning it reports, and leave its config unchanged.
