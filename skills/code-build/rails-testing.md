# Testing

Read this before you write a test. Use `/test-design` to decide which behaviors to test, and this file for how to write them.

## Integration tests through the API

Test each endpoint as the client calls it, with the same path, method, headers, and JSON body. Assert on the status and the JSON that comes back, and on the database change when the request writes.

```ruby
require "test_helper"

class Cards::CommentsTest < ActionDispatch::IntegrationTest
  test "a user comments on a card" do
    assert_difference -> { cards(:launch).comments.count }, 1 do
      post card_comments_path(cards(:launch)),
        params: { comment: { body: "Nice" } },
        headers: auth_headers(users(:ada)),
        as: :json
    end

    assert_response :created
    assert_equal "Nice", response.parsed_body["body"]
  end

  test "a comment needs a body" do
    post card_comments_path(cards(:launch)),
      params: { comment: { body: "" } },
      headers: auth_headers(users(:ada)),
      as: :json

    assert_response :unprocessable_entity
  end
end
```

- Pass `as: :json`. Rails then encodes the params as a JSON body, as the client sends them.
- Read the reply with `response.parsed_body`.
- Put a helper such as `auth_headers(user)` in `test/test_helper.rb`, and have it build the same `Authorization: Bearer` header the client sends.
- Cover the 401, 403, and 404 cases once per controller, with a request from the wrong user or with no token.

## Model tests

Write a model test when a domain method has branches that one API request reaches only one at a time.

```ruby
class OrderTest < ActiveSupport::TestCase
  test "a shipped order can't be cancelled" do
    assert_raises(Order::AlreadyShipped) { orders(:shipped).cancel(by: users(:ada)) }
  end
end
```

Don't test what Rails already guarantees, such as that `belongs_to` loads the parent or that `presence: true` rejects `nil`.

Don't add a parameter, a flag, or a branch to app code only so a test can reach a state. Build the state with a fixture, or replace the external client as the last section shows.

## Fixtures

Load test data from YAML in `test/fixtures/`, and refer to rows by label.

```yaml
# test/fixtures/cards.yml
launch:
  board: marketing
  title: Launch
  created_at: <%= 2.days.ago %>

# test/fixtures/comments.yml
first:
  card: launch
  author: ada
  body: First
```

- Give each fixture a label that says what's special about it, such as `shipped` or `expired`.
- Add a fixture when several tests need the same row. Build a one-off record inside the test with `create!`.
- Don't add a factory gem.

## Time

Freeze or move the clock with `travel_to`, and never compare with `Time.now` taken in a different line.

```ruby
travel_to 31.days.from_now do
  assert orders(:pending).expired?
end
```

## Jobs

Assert that the domain method enqueued a job with `assert_enqueued_with`, and run it inline with `perform_enqueued_jobs` when the test needs its effect.

```ruby
assert_enqueued_with(job: Order::ReceiptJob, args: [orders(:paid), { user: users(:ada) }]) do
  orders(:paid).ship!
end
```

## External HTTP

A test never calls a real external service. Wrap each external API in one class in `app/models`, such as `Payments`, that sends the request through a client object and parses the reply. Give the class a `cattr_accessor :client` that an initializer sets to the real HTTP client, and have the test swap in a fake.

```ruby
class FakePaymentsClient
  def charge(cents:, token:)
    { "id" => "ch_test", "status" => "succeeded", "amount" => cents }
  end
end

class OrderPaymentTest < ActiveSupport::TestCase
  setup do
    @real_client = Payments.client
    Payments.client = FakePaymentsClient.new
  end

  teardown { Payments.client = @real_client }

  test "paying an order marks it paid" do
    orders(:pending).pay(token: "tok_test")

    assert orders(:pending).reload.paid?
  end
end
```

- Replace the client, never `Payments` itself. Then the test still runs the parser that checks the reply.
- Copy the fake's reply from a real response in the service's docs. The parser then meets the format the service sends.
- Minitest 6 doesn't include `stub`. Don't add a mocking or HTTP stubbing gem for one fake.
