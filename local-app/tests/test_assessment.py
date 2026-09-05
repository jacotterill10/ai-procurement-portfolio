import unittest,copy,json,os
from unittest.mock import patch
import assessment as a
import model
class Tests(unittest.TestCase):
    def setUp(self):self.b=copy.deepcopy(a.SEED)
    def response(self):
        fs=a.baseline(self.b)
        for f in fs:
            if f['status']=='gap':f.update(status='missing',rationale='Further evidence needed')
        return {'pack_sha256':a.digest(self.b),'findings':fs}
    def test_baseline_does_not_verify_yes(self):
        fs=a.baseline(self.b);self.assertEqual(fs[1]['status'],'claim_only');self.assertEqual(sum(f['status']=='applicability_review' for f in fs),3)
    def test_valid_citation(self):
        r=self.response();r['findings'][0].update(status='gap',evidence=[{'document_id':'DOC-02','quote':'No opt-out addendum is attached.'}]);self.assertEqual(len(a.validate_findings(self.b,r)),10)
    def test_invented_quote_rejected(self):
        r=self.response();r['findings'][0].update(status='supported',evidence=[{'document_id':'DOC-02','quote':'This tool is compliant.'}])
        with self.assertRaises(ValueError):a.validate_findings(self.b,r)
    def test_changed_pack_rejected(self):
        r=self.response();self.b['intake']['purpose']='changed'
        with self.assertRaises(ValueError):a.validate_findings(self.b,r)
    def test_ai_cannot_resolve_legal_scope(self):
        r=self.response();r['findings'][6]['status']='claim_only'
        with self.assertRaises(ValueError):a.validate_findings(self.b,r)
    def test_approval_requires_reviews(self):
        r=a.result(self.b,'readiness',a.baseline(self.b))
        d={'decision':'conditional_approval','reviewer':'James','rationale':'Pilot only','conditions':'No personal data until privacy review.'}
        with self.assertRaises(ValueError):a.decision(r,d)
        for f in r['findings']:a.review(r,dict(requirement_id=f['requirement_id'],reviewer='James',disposition='accepted',note='Finding acknowledged; condition required.'))
        self.assertEqual(a.decision(r,d)['decisions'][0]['decision'],'conditional_approval')
    def test_exclusion_requires_reason(self):
        self.b['requirements'][0].update(applicability='not_applicable',notes='')
        with self.assertRaises(ValueError):a.validate(self.b)
    def test_adapter_mocked_only(self):
        data={'status':'completed','model':'test-model','output':[{'type':'message','content':[{'type':'output_text','text':json.dumps(self.response())}]}]}
        class Reply:
            def __enter__(self):return self
            def __exit__(self,*args):pass
            def read(self,n):return json.dumps(data).encode()
        with patch.dict(os.environ,{'OPENAI_API_KEY':'dummy-test','PROCUREMENT_MODEL':'test-model'}),patch('urllib.request.urlopen',return_value=Reply()) as call:
            findings,name=model.analyse(self.b);self.assertEqual(len(findings),10)
            request=call.call_args[0][0];sent=json.loads(request.data);self.assertFalse(sent['store']);self.assertNotIn('dummy-test',json.dumps(sent))
            data['status']='incomplete'
            with self.assertRaises(ValueError):model.analyse(self.b)
if __name__=='__main__':unittest.main()
