# Email

Read this before you add a mailer or an email template, or change how mail goes out.

## Mail setup in the app

Check the setup first. In a new Rails app, `ApplicationMailer` sets a placeholder `from:` address and the `mailer` layout, which has an HTML and a text version in `app/views/layouts/`. The test environment uses the `:test` delivery method. Production sets `default_url_options` to a placeholder host and has no `smtp_settings`, so it can't send mail until someone changes both. Ask the person which mail service to use before you configure one.

## One mailer per domain area

Give each model that sends email its own mailer, such as `OrderMailer`, and pass the records with `with`.

```ruby
class OrderMailer < ApplicationMailer
  def receipt
    @order = params.fetch(:order)
    @user = params.fetch(:user)

    mail to: @user.email, subject: "Your order ##{@order.number}"
  end
end
```

- Read each param with `params.fetch`, so a caller that forgets one gets a `KeyError` that names it.
- Keep the mailer action to setting instance variables and calling `mail`. A rule about who gets the email or when belongs on the model.
- Write a text template for each email, as in `app/views/order_mailer/receipt.text.erb`, and an HTML one beside it when the email needs links or formatting. Rails sends both as one multipart message.
- Write the HTML with inline styles and tables, since many mail clients drop `<style>` blocks and SVG images.

## Sending

Send from the domain method, after the transaction commits, with `deliver_later`.

```ruby
def ship!
  transaction do
    update!(status: :shipped)
    shipments.create!(address: shipping_address)
  end
  OrderMailer.with(order: self, user: user).shipped.deliver_later
end
```

- `deliver_later` enqueues an `ActionMailer::MailDeliveryJob`, which runs on the app's queue backend. Read [rails-jobs.md](rails-jobs.md) for what that backend is and how enqueue and commit interact.
- Use `deliver_now` only inside a job that exists to send the email.
- Send to many users with `ActionMailer.deliver_all_later(messages)`, which enqueues every message in one call.
- Leave out an `after_create` callback that sends mail. The domain method that triggers the email sends it.

## Links and times in an email

- Links in an email open the client, not the API. In an API-only app, read the client's base URL with `ENV.fetch` in a config file, and build each link from it.
- Render times in the recipient's zone when the user has one, with `Time.use_zone(user.time_zone) { ... }` around the `mail` call.
- Write a link that acts without sign-in, such as unsubscribe, with a signed token from `generates_token_for`. Read [rails-notifications.md](rails-notifications.md#unsubscribe) for the unsubscribe endpoint.

```ruby
class User < ApplicationRecord
  generates_token_for :unsubscribe, expires_in: 1.month
end

class NotificationMailer < ApplicationMailer
  after_action :set_unsubscribe_headers

  private
    def set_unsubscribe_headers
      token = @user.generate_token_for(:unsubscribe)
      headers["List-Unsubscribe"] = "<#{unsubscribe_url(token: token)}>"
      headers["List-Unsubscribe-Post"] = "List-Unsubscribe=One-Click"
    end
end
```

The two `List-Unsubscribe` headers let a mail client show its own one-click unsubscribe button.

## Delivery errors

Whether a failed delivery retries, gets dropped, or alerts someone is the person's call. Ask, and list the errors the service raises.

The mechanism, once the person has decided, is a delivery job with the chosen `retry_on` and `discard_on`, set on the mailer:

```ruby
class MailDeliveryJob < ActionMailer::MailDeliveryJob
  retry_on Net::OpenTimeout, Net::ReadTimeout, wait: :polynomially_longer
end

class ApplicationMailer < ActionMailer::Base
  self.delivery_job = MailDeliveryJob
end
```

Don't set `raise_delivery_errors = false`. An address the service rejects then fails without a trace.

## Previews

Write a preview for each email in `test/mailers/previews/`. Rails serves them at `/rails/mailers` in development.

```ruby
class OrderMailerPreview < ActionMailer::Preview
  def receipt
    OrderMailer.with(order: Order.first, user: User.first).receipt
  end
end
```

## Testing mail

Test the content in a mailer test, and test that the domain method sends it in the model or integration test.

```ruby
class OrderMailerTest < ActionMailer::TestCase
  test "the receipt names the order" do
    mail = OrderMailer.with(order: orders(:paid), user: users(:ada)).receipt

    assert_equal [users(:ada).email], mail.to
    assert_match orders(:paid).number, mail.text_part.body.to_s
  end
end

test "shipping emails the buyer" do
  assert_enqueued_email_with OrderMailer, :shipped, params: { order: orders(:paid), user: users(:ada) } do
    orders(:paid).ship!
  end
end
```

- Assert on the recipient, the subject, and the facts in the body. Don't assert on the HTML markup.
- `assert_emails 1` checks mail that was delivered, and `assert_enqueued_emails 1` checks mail that waits in the queue. Wrap the code in `perform_enqueued_jobs` when you assert on delivered mail.
