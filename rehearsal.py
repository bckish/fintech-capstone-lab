"""Transactional rehearsal on in-memory fixtures. No API clients or shell."""
import sqlite3
from governance import handler
from controls import incident


def contain(db, event):
    decision = handler(event)
    obj = event['detail']['resourcesAffected']['s3Object']
    key = (event['account'],event['region'],obj['path'],obj['versionId'])
    if not all(key):
        raise ValueError('require an immutable version')
    with db:
        db.execute('CREATE TABLE IF NOT EXISTS audit(id TEXT PRIMARY KEY, decision TEXT)')
        if not db.execute('INSERT OR IGNORE INTO audit VALUES (?,?)',
                          (decision['audit_id'],decision['decision'])).rowcount:
            return 'duplicate'
        if decision['decision'] != 'propose-quarantine':
            return 'unchanged'
        matched = db.execute('UPDATE objects SET isolated=1 WHERE account=? AND region=? AND path=? AND version=?',key)
        if matched.rowcount != 1:
            raise ValueError('missing or ambiguous version')
        return 'isolated in simulation'


def rehearse():
    db = sqlite3.connect(':memory:')
    db.execute('CREATE TABLE objects(account,region,path,version,isolated)')
    db.executemany('INSERT INTO objects VALUES (?,?,?,?,0)',
                   [('demo','eu-west-1','lab/item',v) for v in ('1','2')])
    db.commit()
    event = {'source':'aws.macie','detail-type':'Macie Finding','account':'demo','region':'eu-west-1',
             'detail':dict(id='case',resourcesAffected=dict(s3Object=dict(path='lab/item',versionId='2')),
                           classificationDetails=dict(result=dict(status=dict(code='COMPLETE'),
                           sensitiveData=[dict(category='PERSONAL_INFORMATION')])))}
    result = [contain(db,event),contain(db,event)]
    result.extend(db.execute('SELECT version,isolated FROM objects ORDER BY version').fetchall())
    db.close()
    return result


if __name__ == '__main__':
    print(rehearse())
    print(incident([dict(errors=i%2,latency_ms=29+i) for i in range(10)],
                   dict(errors=90,latency_ms=450),dict(name='payment',reason='CrashLoopBackOff'),
                   'fintech-payment:v1'))
