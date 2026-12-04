from django.conf import settings

def publish(channel, event, payload):
    credentials = settings.PUSHER
    if not all(credentials.get(key) for key in ("app_id", "key", "secret")):
        return
    try:
        import pusher
        client = pusher.Pusher(**credentials)
        client.trigger(channel, event, payload)
    except Exception:
        # Game state is persisted first; a transient Pusher outage must not undo it.
        return
