"""Offline release controls. No credentials, subprocesses or Kubernetes client."""
import ast
import collections
import math
import re
import statistics

# Tiny labeled corpus for a bag-of-tokens multinomial naive Bayes demonstration.
TRAIN = [
    (1, "eval(request.data)"), (1, "exec(user_input)"),
    (1, "subprocess.run(command, shell=True)"), (1, "os.system(user_input)"),
    (1, "pickle.loads(request.data)"), (0, "json.loads(payload)"),
    (0, "subprocess.run(args, check=True)"), (0, "print(result)"),
    (0, "int(value)"), (0, "len(rows)")
]


def tokens(line):
    return re.findall(r'[a-z_]+', line.lower())


def review(source):
    tree = ast.parse(source)
    counts = [collections.Counter(t for label, line in TRAIN if label == y
                                  for t in tokens(line)) for y in (0, 1)]
    vocab = set(counts[0]) | set(counts[1])
    findings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
            if any(re.search('password|secret|api_key|token', ast.unparse(t), re.I)
                   for t in node.targets):
                findings.append((node.lineno, 'literal credential'))
        if isinstance(node, ast.Call):
            words = tokens(ast.unparse(node))
            scores = [sum(math.log((c[w]+1)/(sum(c.values())+len(vocab)))
                          for w in words if w in vocab) for c in counts]
            if scores[1] > scores[0]:
                findings.append((node.lineno, 'model suggests review'))
            if ast.unparse(node.func) in {'eval', 'exec', 'os.system', 'pickle.loads'}:
                findings.append((node.lineno, 'unsafe call'))
    return sorted(set(findings))


def incident(history, current, pod, stable):
    if len(history) < 5:
        raise ValueError('need five baseline windows')
    signals = []
    for key in ('errors', 'latency_ms'):
        series = [r[key] for r in history]
        m = statistics.median(series)
        mad = statistics.median(abs(v-m) for v in series)
        if current[key] > m + 4 * max(1, mad):
            signals.append(key)
    if not signals:
        return None
    if pod['name'] != 'payment' or pod['reason'] != 'CrashLoopBackOff':
        return {'signals': signals, 'action': 'investigate'}
    if not re.fullmatch(r'fintech-payment:v[0-9]+', stable):
        raise ValueError('unapproved image')
    return {'signals': signals, 'action': 'review rollback', 'patch': [
        {'op': 'test', 'path': '/spec/template/spec/containers/0/name', 'value': 'payment'},
        {'op': 'replace', 'path': '/spec/template/spec/containers/0/image', 'value': stable}]}


def scale(backlog, per_worker=20):
    if type(backlog) is not int or backlog < 0 or per_worker <= 0:
        raise ValueError('invalid queue')
    return max(1, min(8, math.ceil(backlog/per_worker)))


if __name__ == '__main__':
    import sys
    from pathlib import Path
    failed = False
    for path in sys.argv[1:]:
        for line, reason in review(Path(path).read_text()):
            print(f'{path}:{line} {reason}')
            failed |= reason != 'model suggests review'
    sys.exit(int(failed))
