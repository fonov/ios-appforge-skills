# Transient Feedback Scaffold

During app construction, provide one app-wide queued bottom-safe-area toast presenter for brief non-blocking validation and operation feedback. It uses semantic tokens, supports severity and an optional action, auto-dismisses, and announces with VoiceOver. This is a weak scaffold default and may be replaced by a product-specific component that preserves the same behavior.

Exclude StoreKit states, permissions, destructive actions, and terminal failures requiring recovery; those retain system or dedicated modal presentation.
