from typing import Callable


def _reraise(_1, _2: Exception):
    raise


def observe_method[Self, Result](
        observers: Callable[[Self], list[Callable[[Result], None]]],
        handle_observer_fail: Callable[[Self, Exception], None] = _reraise
):
    def decorator(observee: Callable[[Self, ...], Result]):
        def wrapper(self: Self, *args, **kwargs):
            result = observee(self, *args, **kwargs)

            for observer in observers(self):
                try:
                    observer(result)
                except Exception as e:
                    handle_observer_fail(self, e)

            return result
        return wrapper
    return decorator
