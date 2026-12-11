import unittest
from controls import review, incident, scale
from governance import handler, redact


class Release(unittest.TestCase):
    def test_review(self):
        findings = review("password='fixture'\neval(request.data)")
        self.assertIn((2, 'model suggests review'), findings)
        self.assertIn((2, 'unsafe call'), findings)
        self.assertIn((1, 'literal credential'), findings)
        self.assertEqual(review('int(value)'), [])

    def test_scale(self):
        self.assertEqual([scale(n) for n in (0,20,21,200)], [1,1,2,8])
        with self.assertRaises(ValueError):
            scale(-1)

    def test_rollback(self):
        base = [{'latency_ms':20,'errors':0}]*5
        now = dict(latency_ms=150, errors=9)
        pod = dict(name='payment', reason='CrashLoopBackOff')
        self.assertIsNone(incident(base,base[0],pod,''))
        self.assertEqual(incident(base,now,pod,'fintech-payment:v2')['patch'][1]['value'],'fintech-payment:v2')
        with self.assertRaises(ValueError):
            incident(base,now,pod,'unknown')
        self.assertNotIn('patch', incident(base,now,dict(pod,name='ledger'),''))

    def test_redact(self):
        self.assertEqual(redact('a1234z',[dict(BeginOffset=1,EndOffset=4),dict(BeginOffset=2,EndOffset=5)]),'a[REDACTED]z')
        with self.assertRaises(ValueError):
            redact('x',[dict(BeginOffset=0,EndOffset=2)])

    def test_governance(self):
        result = dict(status=dict(code='COMPLETE'), sensitiveData=[{'category':'PERSONAL_INFORMATION'}])
        e = {'source':'aws.macie','detail-type':'Macie Finding','account':'fixture','region':'eu-central-1',
             'detail':dict(id='case',resourcesAffected=dict(s3Object=dict(path='private/name')),
                           classificationDetails=dict(result=result))}
        a = handler(e)
        self.assertEqual(a,handler(e))
        self.assertNotIn('private',str(a))
        self.assertEqual(a['decision'],'propose-quarantine')
        self.assertFalse(a['applied'])
        e['region']='eu-west-1'
        self.assertNotEqual(a['audit_id'],handler(e)['audit_id'])
        result['status']['code']='PARTIAL'
        self.assertEqual(handler(e)['decision'],'manual-review')

    def test_features(self):
        import csv, tempfile
        from features import build
        from pathlib import Path
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'sample.csv'
            build(path)
            previous = path.read_bytes()
            build(path)
            self.assertEqual(previous,path.read_bytes())
            with path.open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(len(rows),800)
            self.assertEqual(len(set(r['account_id'] for r in rows)),50)
            self.assertLess(rows[0]['event_timestamp'],rows[50]['event_timestamp'])

    def test_isolation(self):
        from rehearsal import rehearse
        self.assertEqual(rehearse(),['isolated in simulation','duplicate',('1',0),('2',1)])
