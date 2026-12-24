import json, sys, time, gc
import msgspec
from typing import Optional

class Address(msgspec.Struct):
    street: str
    city: str
    zip: str

class User(msgspec.Struct, omit_defaults=True):
    id: int
    name: str
    email: str
    address: Address
    tags: list[str] = []
    phone: Optional[str] = None

class Point(msgspec.Struct):
    x: int
    y: int

class Strict(msgspec.Struct, forbid_unknown_fields=True, tag=True):
    a: int
    b: str

users = [User(i, f"n{i}", f"n{i}@x.org", Address("s", "c", "1"), ["a", "b"]) for i in range(100)]
points = [Point(i, i) for i in range(200)]
strict = [Strict(i, "b") for i in range(200)]
je, me = msgspec.json.Encoder(), msgspec.msgpack.Encoder()
js, ms = msgspec.json.Encoder(order="sorted"), msgspec.msgpack.Encoder(order="sorted")
ju, jp, jst = je.encode(users), je.encode(points), je.encode(strict)
mu = me.encode(users)
du, dp = msgspec.json.Decoder(list[User]), msgspec.json.Decoder(list[Point])
dst, dmu = msgspec.json.Decoder(list[Strict]), msgspec.msgpack.Decoder(list[User])
bu = msgspec.to_builtins(users)

def define():
    class T(msgspec.Struct):
        a: int
        b: str
        c: int = 1

cases = {
    "json encode users": lambda: je.encode(users),
    "json encode points": lambda: je.encode(points),
    "json encode users sorted": lambda: js.encode(users),
    "msgpack encode users": lambda: me.encode(users),
    "msgpack encode points": lambda: me.encode(points),
    "msgpack encode users sorted": lambda: ms.encode(users),
    "to_builtins users": lambda: msgspec.to_builtins(users),
    "to_builtins users sorted": lambda: msgspec.to_builtins(users, order="sorted"),
    "json decode users": lambda: du.decode(ju),
    "json decode points": lambda: dp.decode(jp),
    "json decode strict tagged": lambda: dst.decode(jst),
    "msgpack decode users": lambda: dmu.decode(mu),
    "convert users": lambda: msgspec.convert(bu, list[User]),
    "define a struct": define,
}
gc.disable()
out = {}
for name, fn in cases.items():
    n = 1
    while True:
        t = time.perf_counter()
        for _ in range(n): fn()
        d = time.perf_counter() - t
        if d > 0.004: break
        n *= 2
    best = d / n
    for _ in range(10):
        t = time.perf_counter()
        for _ in range(n): fn()
        best = min(best, (time.perf_counter() - t) / n)
    out[name] = best * 1e6
    gc.collect()
print(json.dumps(out))
