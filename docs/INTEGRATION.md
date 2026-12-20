# GODASE AI — Embeddable Widget Integration Guide

## 1. Overview
The GODASE AI widget compiles (`apps/widget`) into a self-contained IIFE bundle (`dist/widget.js`) registering the `<godase-chat-widget>` Custom Element with **Shadow DOM** CSS isolation. Host page styles cannot distort the widget, and widget styles cannot alter the host page.

---

## 2. Production Website Integration Snippet

Once hosted at your authorized domain (behind Nginx or CDN), embed the following snippet right before `</body>`:

```html
<script
  src="https://YOUR-WIDGET-DOMAIN/widget.js"
  data-api-url="https://YOUR-API-DOMAIN/api/v1"
  data-company="godase"
  data-lang="en">
</script>
```

### Supported Script Attributes
| Attribute | Default | Description |
| :--- | :--- | :--- |
| `data-api-url` | `/api/v1` | Base URL of the GODASE AI FastAPI backend (`/api/v1`) |
| `data-company` | `godase` | Company identifier |
| `data-lang` | `en` | Initial UI language (`en`, `mr`, or `hi`) |
| `data-demo` | `false` | Set `"true"` ONLY on demo/sandbox sites so analytics isolate demo sessions (`is_demo=true`) |
| `data-open` | `false` | Set `"true"` to open the chat window immediately on load |

---

## 3. Host CSP & CORS Requirements
When embedding on `https://www.godaseconsultancy.com`:
1. Add the widget origin to `script-src` and the API origin to `connect-src` in the host's Content Security Policy (`CSP`).
2. Add `https://www.godaseconsultancy.com` to `CORS_ALLOWED_ORIGINS` in the backend `.env`.
3. Never place API keys, database URLs, or admin tokens inside HTML embed attributes.

---

## 4. Programmatic Web Component Usage
You can also render the tag directly in Angular/React/HTML templates:
```html
<godase-chat-widget
  data-api-url="https://YOUR-API-DOMAIN/api/v1"
  data-company="godase"
  data-lang="mr">
</godase-chat-widget>
<script src="https://YOUR-WIDGET-DOMAIN/widget.js" defer></script>
```
