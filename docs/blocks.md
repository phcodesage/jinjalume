# Jinjalume UI blocks

UI blocks are composition-level templates for common application screens. They use the same server-rendered macros as the component gallery and do not require Flowbite, a JavaScript framework, or a client-side router.

The demo previews these blocks at `/blocks`:

- `/login` — login form with email, password, remember-me, forgot-password, and validation states
- `/signup` — account creation form with password confirmation, terms consent, and validation states
- `/admin` — responsive admin dashboard with sidebar navigation, mobile details menu, KPI cards, an order table, and activity timeline

## Authentication shell

```jinja
{% from "jinjalume/blocks/auth.html" import auth_shell, login_form %}

{% call auth_shell(
    "Welcome back",
    description="Sign in to continue to your workspace.",
    eyebrow="Sign in",
    alternate_label="New here?",
    alternate_href="/signup",
    alternate_text="Create an account"
) %}
  {{ login_form(action="/login", forgot_href="/forgot-password") }}
{% endcall %}
```

Signature: `auth_shell(title, description=None, eyebrow="Welcome", alternate_label=None, alternate_href=None, alternate_text=None, class_name="")`

The caller block contains the form or other authentication content. The shell supplies a responsive split layout, a branded desktop panel, a mobile brand link, and an alternate-action footer.

## Login and signup forms

```jinja
{% from "jinjalume/blocks/auth.html" import login_form, signup_form %}

{{ login_form(
    action="/login",
    email="person@example.com",
    email_error="Use your work email.",
    password_error="Enter your password."
) }}

{{ signup_form(
    action="/signup",
    name="Taylor Morgan",
    email="taylor@example.com",
    password_error="Use at least 8 characters."
) }}
```

Signatures:

- `login_form(action="", method="post", email="", remember=False, email_error=None, password_error=None, form_error=None, forgot_href="#", submit_label="Sign in", class_name="")`
- `signup_form(action="", method="post", name="", email="", name_error=None, email_error=None, password_error=None, confirmation_error=None, terms_error=None, form_error=None, terms_href="#", submit_label="Create account", class_name="")`

Both forms use the existing input and button primitives, so errors are exposed through `aria-invalid` and linked descriptions. The forms submit normally with `POST`; validation and authentication remain the consuming application's responsibility.

## Dashboard shell

```jinja
{% from "jinjalume/blocks/dashboard.html" import dashboard_shell, stat_card %}

{% call dashboard_shell(
    title="Overview",
    description="Monitor your workspace performance.",
    nav_items=[
        {"label": "Overview", "href": "/admin"},
        {"label": "Customers", "href": "/customers", "badge": "24"}
    ],
    active_item="Overview",
    user_name="Alex Morgan",
    user_email="alex@example.com"
) %}
  <div class="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
    {{ stat_card("Total revenue", "$48,294", change="+12.8%", icon="$") }}
    {{ stat_card("Open tickets", "18", change="-4.5%", trend="down", icon="!") }}
  </div>
{% endcall %}
```

Signatures:

- `dashboard_nav(nav_items=[], active_item="Overview", class_name="")`
- `stat_card(label, value, change=None, trend="up", note=None, icon=None, class_name="")`
- `dashboard_shell(title="Overview", description=None, nav_items=[], active_item="Overview", user_name="Alex Morgan", user_email="alex@example.com", class_name="")`

`nav_items` accepts mappings with `label`, `href`, optional `badge`, and optional `active` keys. The dashboard shell renders a desktop sidebar and a native `<details>` mobile menu. Put tables, charts, filters, or other application-specific content in the caller block.

## Messenger

A two-pane chat and calling layout in the classic desktop messenger style: a 360px conversation pane with presence, tabs, and unread badges; a conversation with flat light blue and grey bubbles, file and call messages; and a composer that posts a normal form. Phone-sized screens and call screens are included. Preview them at `/messenger` and `/messenger/mobile` in the demo.

```jinja
{% from "jinjalume/blocks/messenger.html" import messenger_shell %}

{{ messenger_shell(
    user={"name": "Alex Morgan", "status": "online", "mood": "Shipping"},
    favorites=[{"id": "maya", "name": "Maya Santos", "status": "online", "time": "6:12 AM", "preview": "Call me at 7?"}],
    chats=[{"id": "design", "name": "Design team", "status": "away", "time": "5:48 AM", "preview": "New icons", "unread": 3}],
    contact={"name": "Maya Santos", "status": "online", "subtitle": "Active now"},
    messages=[
        {"kind": "date", "label": "Today"},
        {"sender": "them", "time": "6:02 AM", "texts": ["Morning!"]},
        {"sender": "me", "time": "6:04 AM", "texts": ["Hi!"], "seen": True}
    ],
    active_chat="maya",
    composer_action="/messages"
) }}
```

Signatures:

- `messenger_shell(user, chats=[], favorites=[], contact={}, messages=[], active_chat=None, composer_action="", typing=None, badges={}, app_name="Huddle", height="h-[calc(100vh-2rem)]", class_name="")`
- `messenger_sidebar(user, chats=[], favorites=[], active_chat=None, active_tab="chats", search_action="", badges={}, class_name="")`
- `conversation_header(contact, compact=False, back_href=None)`
- `message_thread(messages=[], contact_name="", typing=None, compact=False)` and `message_group(group, contact_name="", show_avatar=True, compact=False)`
- `message_composer(action="", method="post", compact=False, placeholder="Type a message")`
- `call_stage(contact, user_name="You", duration="00:00")`, `call_controls(compact=False)`, `incoming_call(caller_name, subtitle="is calling", ...)`, `call_history(calls=[])`
- `mobile_chat_list(user, chats=[], favorites=[], active_chat=None, new_chat_href="#new-chat", badges={})`, `mobile_conversation(contact, messages=[], composer_action="", back_href="#chats", typing=None)`, `mobile_call(contact, duration="00:00")`
- `phone_frame(label=None, time="9:41", dark=False)` wraps a caller block in a device frame for previews
- `presence_avatar(name, status=None, size="md", src=None)` and `msg_icon(name, class_name="h-5 w-5")`

Data shapes:

- A chat: `id`, `name`, `status` (`online`, `away`, `busy`, `offline`), `time`, `preview`, optional `unread`, `missed_call`, and `href`.
- A message group: `sender` (`me` or `them`), `time`, `texts` (a list), optional `file` (`name`, `size`, `type`, `href`), `reaction`, and `seen`. Use `kind: "date"` with `label` for a day divider and `kind: "call"` with `label` and `duration` for a call summary.

Colors come from the `--jl-msg-*` tokens in `static/src/input.css`, with light defaults and dark values under `[data-theme="dark"]`. The app name in the window bar is a placeholder; pass your own with `app_name`.

### Backing it with Supabase

The block only renders data, so any store works. With Supabase, a typical schema is:

- `profiles` (`id` → `auth.users`, `display_name`, `avatar_url`, `mood`, `status`, `last_seen`)
- `conversations` (`id`, `is_group`, `title`, `last_message_at`) and `conversation_members` (`conversation_id`, `user_id`, `last_read_at`, `favorite`)
- `messages` (`id`, `conversation_id`, `sender_id`, `body`, `kind`, `file_path`, `created_at`) and `reactions`
- `calls` (`id`, `conversation_id`, `type`, `status`, `started_at`, `ended_at`)

Enable row level security so members can only read their own conversations. In Flask, load rows with the `supabase` Python client, map them to the shapes above (group consecutive messages from the same sender into one group), and render the block. For live updates, subscribe to the `messages` table with Supabase Realtime in a small script, or poll the thread with HTMX (`hx-get` on the thread with `hx-trigger="every 3s"`). Store files in a private Storage bucket and pass signed URLs as `file.href`.
