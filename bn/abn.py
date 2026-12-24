import json, subprocess, sys, statistics as st
rounds, script, *ps = sys.argv[1:]
r = {p: [] for p in ps}
for i in range(int(rounds)):
    for p in (ps if i % 2 == 0 else ps[::-1]):
        r[p].append(json.loads(subprocess.run([p + "/bin/python", script], capture_output=True, text=True, check=True).stdout))
print(f"{'case':28}" + "".join(f"{p:>10}" for p in ps) + "    change   change of the best run")
for k in r[ps[0]][0]:
    m = [st.median(d[k] for d in r[p]) for p in ps]
    b = [min(d[k] for d in r[p]) for p in ps]
    print(f"{k:28}" + "".join(f"{x:10.2f}" for x in m) + f"{(m[1] / m[0] - 1) * 100:+9.1f}%{(b[1] / b[0] - 1) * 100:+9.1f}%")
