# Transient Feedback Pattern

Use this pattern for brief, non-blocking app feedback.

## Contract

- A `ToastMessage` carries severity, localized text, optional action title, and optional action.
- A main-actor `ToastCenter` owns a FIFO queue and exposes one current message.
- The presenter sits above the bottom safe area, uses semantic surface and border tokens, and does not obscure a pinned primary action.
- Messages auto-dismiss after roughly 3–5 seconds, remain manually dismissible when practical, and announce through `UIAccessibility.Notification.announcement`.
- Accessibility identifiers should include a stable host such as `toast.message`.
- Tests cover queue order, auto-dismiss, action invocation, and replacement across modal/sheet routes.

## Use For

- Missing-field validation where focus moves to the field.
- Short save, import, export, copy, settings, or sharing results.
- Lightweight retryable network/operation failures that do not end the primary workflow.

## Never Use For

- StoreKit pending, cancellation, restore, or purchase errors requiring acknowledgement.
- Permission requests or denied-permission recovery.
- Destructive confirmation.
- Terminal generation/build/import failure requiring an explicit retry or recovery screen.

When ComponentsKit provides an equivalent snackbar/toast, adapt this contract to that component instead of creating a parallel visual system.
