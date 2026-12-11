"""Macie EventBridge adapter. Only produce an audit decision, never mutate S3."""
import hashlib
import json


def handler(event, context=None):
    if event['source'] != 'aws.macie' or event['detail-type'] != 'Macie Finding':
        raise ValueError('unexpected event')
    finding = event['detail']
    obj = finding['resourcesAffected']['s3Object']
    result = finding['classificationDetails']['result']
    identity = [event['account'], event['region'], obj['path'], obj.get('versionId'), finding['id']]
    digest = hashlib.sha256(json.dumps(identity).encode()).hexdigest()
    if result['status']['code'] != 'COMPLETE':
        action = 'manual-review'
    elif result.get('sensitiveData') or result.get('customDataIdentifiers', {}).get('totalCount', 0):
        action = 'propose-quarantine'
    else:
        action = 'no-detection'
    return dict(audit_id=digest, region=event['region'], decision=action, applied=False)


def redact(text, entities):
    # Comprehend DetectPiiEntities response, character offsets.
    out, end = [], 0
    for item in sorted(entities, key=lambda x: x['BeginOffset']):
        a, b = item['BeginOffset'], item['EndOffset']
        if not 0 <= a < b <= len(text):
            raise ValueError('invalid entity span')
        if a >= end:
            out.extend((text[end:a], '[REDACTED]'))
        end = max(end, b)
    return ''.join(out) + text[end:]
