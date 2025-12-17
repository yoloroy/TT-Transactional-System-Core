from typing import Callable


def _reraise(_1, _2: Exception):
    raise


def observe_method_kwargs[Self, Args, Result](
        observers: Callable[[Self], list[Callable[[Args, Result], None]]],
        handle_observer_fail: Callable[[Self, Exception], None] = _reraise
):
    def decorator(observee: Callable[[Self, Args], Result]):
        def wrapper(self: Self, **kwargs):
            result = observee(self, **kwargs)

            for observer in observers(self):
                try:
                    observer(result, **kwargs)
                except Exception as e:
                    handle_observer_fail(self, e)

            return result
        return wrapper
    return decorator
