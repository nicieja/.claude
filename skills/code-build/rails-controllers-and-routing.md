# Controllers and routing

Read this before you add a controller, a route, authentication, or rate limiting.

## An action makes one model call

The controller turns a request into one model call and turns the result into JSON. Logic that decides something about the domain belongs on the model, where a model test calls it without HTTP.

```ruby
# Wrong: the controller decides the domain rule.
def create
  order = Current.user.orders.find(params[:order_id])
  head :forbidden and return if order.shipped?
  order.create_cancellation!(user: Current.user)
  order.line_items.each { |item| item.product.increment!(:stock, item.quantity) }
  head :no_content
end

# Right: the model owns the rule.
def create
  @order.cancel(by: Current.user)
  head :no_content
end
```

When the rule can refuse, the model raises, and the model's error class says why. Decide with the person whether a refusal the client can trigger gets its own status. Don't add a `rescue_from` for it on your own.

## Params

Read the request's keys once, with `params.expect`, in a private method.

```ruby
private
  def comment_params
    params.expect(comment: [:body, { tag_ids: [] }])
  end
```

`params.expect` raises `ActionController::ParameterMissing` when the `comment` key is missing or isn't a hash, and Rails answers 400. It drops the keys outside the list, but it doesn't require the keys inside it, and it accepts any scalar for a scalar key. `{ comment: { tag_ids: [1] } }` and `{ comment: { body: false } }` both pass. The model checks each required field and its type, with validations such as `validates :body, presence: true` and a custom `validate` method for a type that the column doesn't enforce. The controller renders the errors with 422. Code that runs after the validations passed doesn't check the values again.

Rails parses a JSON body into `params` when the request sends `Content-Type: application/json`. Reading `request.raw_post` and calling `JSON.parse` skips the permit list.

## Rendering

Render each field the client reads by name.

```ruby
render json: @comment.as_json(only: %i[id body created_at])
render json: @order.summary, status: :created
```

When several actions render the same fields, give the model one method that returns the hash, such as `Order#summary`. Don't add a serializer gem or a view layer for it.

## Authentication

The client of a JSON API sends `Authorization: Bearer <token>`. `ActionController::API` leaves out the token helpers, so include them once in `ApplicationController`.

```ruby
class ApplicationController < ActionController::API
  include ActionController::HttpAuthentication::Token::ControllerMethods

  before_action :authenticate

  private
    def authenticate
      Current.user = authenticate_with_http_token { |token| User.find_by(token_digest: User.digest(token)) }
      head :unauthorized unless Current.user
    end
end
```

`Current` is an `ActiveSupport::CurrentAttributes` subclass in `app/models/current.rb`. It holds the request's user, so models read `Current.user` and controllers don't pass it through each call. Rails resets `Current` after each request, and a job runs later on another thread with `Current.user` set to `nil`. Pass the user to a job as an argument, such as `CardDigestJob.perform_later(card, user: Current.user)`.

Store a digest of the token, never the token itself. Compare with the digest lookup above, or with `ActiveSupport::SecurityUtils.secure_compare`.

Every controller inherits the `before_action`, so an endpoint that answers without a token opts out of it by name:

```ruby
class HealthChecksController < ApplicationController
  skip_before_action :authenticate

  def show
    head :no_content
  end
end
```

A test for each public endpoint calls it without a token and checks its status, so a new `before_action` in `ApplicationController` can't turn it into 401.

## Authorization

The model says what a user may do, and the controller asks.

```ruby
class Comment < ApplicationRecord
  def editable_by?(user)
    author == user
  end
end

class CommentsController < ApplicationController
  before_action :set_comment
  before_action -> { head :forbidden unless @comment.editable_by?(Current.user) }, only: %i[update destroy]
end
```

Most checks don't need a predicate at all: `Current.user.comments.find(params[:id])` already returns 404 for a record the user doesn't own.

## Shared lookups

When several controllers nest under one parent, put the lookup in a controller concern.

```ruby
module OrderScoped
  extend ActiveSupport::Concern

  included do
    before_action :set_order
  end

  private
    def set_order
      @order = Current.user.orders.find(params[:order_id])
    end
end
```

## Rate limiting

Rails limits requests per client with `rate_limit`, which answers 429 when the client goes over.

```ruby
class SessionsController < ApplicationController
  rate_limit to: 10, within: 3.minutes, only: :create
end
```

Limit sign-in, token creation, and endpoints that call a paid external service. `rate_limit` counts in `Rails.cache`, so the store has to be shared across servers in production.

## Routes

Turn each verb into a noun, and give the noun its own controller under the parent's module.

| Action | Route | Controller action |
| --- | --- | --- |
| Cancel an order | `resource :cancellation` | `Orders::CancellationsController#create` |
| Undo the cancel | `resource :cancellation` | `Orders::CancellationsController#destroy` |
| Pin a card | `resource :pin` | `Cards::PinsController#create` |
| Add a comment | `resources :comments` | `Cards::CommentsController#create` |

```ruby
resources :cards, only: %i[index show create] do
  scope module: :cards do
    resource :pin, only: %i[create destroy]
    resources :comments, only: %i[index create]
  end
end

resources :comments, only: %i[update destroy]
```

- Pass `only:` on every `resources` so the routes list only the actions that exist.
- Nest one level deep. A child that has its own ID gets a top-level route for `update` and `destroy`, or use `shallow: true`.
- Leave out `member do` and `collection do` blocks. Each one is a resource that hasn't been named yet.
