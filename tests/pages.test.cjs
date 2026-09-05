const assert=require('node:assert/strict');
globalThis.crypto=require('node:crypto').webcrypto;
const E=require('../docs/engine.js');require('../docs/seed.js');
(async()=>{
 const b=structuredClone(DEMO_PACK);
 assert.equal(await E.digest(b),DEMO_FINDINGS.pack_sha256,'Python / JS pack digests must match');
 assert.equal((await E.validateFindings(b,DEMO_FINDINGS)).length,10);
 const baseline=E.baseline(b);assert.equal(baseline.filter(f=>f.status==='applicability_review').length,3);assert.equal(baseline[1].status,'claim_only');
 const bad=structuredClone(DEMO_FINDINGS);bad.findings[0].evidence[0].quote='Invented quote';await assert.rejects(()=>E.validateFindings(b,bad),/Quotation/);
 const changed=structuredClone(b);changed.intake.purpose='New purpose';await assert.rejects(()=>E.validateFindings(changed,DEMO_FINDINGS),/match/);
 const scope=structuredClone(DEMO_FINDINGS);scope.findings.find(f=>f.requirement_id==='REG-01').status='claim_only';await assert.rejects(()=>E.validateFindings(b,scope),/applicability/);
 const excluded=structuredClone(b);excluded.requirements[0].applicability='not_applicable';excluded.requirements[0].notes='';assert.throws(()=>E.validate(excluded),/Explain/);
 const r={findings:baseline,reviews:{},decisions:[]};const d={decision:'conditional_approval',reviewer:'Test',rationale:'Conditional pilot',conditions:'No customer data until reviewed'};
 assert.throws(()=>E.decision(r,d),/Review/);
 for(const f of baseline)E.review(r,{requirement_id:f.requirement_id,reviewer:'Test',disposition:'accepted',note:'Acknowledged finding'});
 E.decision(r,d);assert.equal(r.decisions.length,1);
 E.review(r,{requirement_id:'POL-01',reviewer:'Test',disposition:'challenged',note:'Needs revised interpretation'});assert.throws(()=>E.decision(r,d),/Review/);
 const fs=require('node:fs'),path=require('node:path');const index=fs.readFileSync(path.join(__dirname,'../docs/index.html'),'utf8');
 for(const m of index.matchAll(/(?:src|href)="(\.\/[^\"]+)"/g))assert.ok(fs.existsSync(path.join(__dirname,'../docs',m[1])),'Asset exists: '+m[1]);
 for(const f of ['app.js','engine.js']){const source=fs.readFileSync(path.join(__dirname,'../docs',f),'utf8');assert.ok(!/\bfetch\s*\(|XMLHttpRequest|api\.openai\.com|OPENAI_API_KEY/.test(source),'No network/model calls in '+f);}
 // Check direct DOM bindings refer to existing IDs (exclude dynamically assembled IDs).
 const app=fs.readFileSync(path.join(__dirname,'../docs/app.js'),'utf8');const ids=new Set([...index.matchAll(/id="([^"]+)"/g)].map(x=>x[1]));
 for(const m of app.matchAll(/\$\('([^']+)'\)/g))assert.ok(ids.has(m[1]),'DOM ID exists: '+m[1]);
 console.log('PASS: digest parity, sample import, baseline, quote/pack/scope validation, exclusion rationale, review/decision gates, assets, DOM bindings and no-network checks.');
})().catch(e=>{console.error(e);process.exit(1)});
