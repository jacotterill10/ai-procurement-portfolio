/* Browser-only assessment engine. No network requests or model calls. */
(function(root){
'use strict';
const clone=x=>JSON.parse(JSON.stringify(x));
// Match Python json.dumps(sort_keys=True, ensure_ascii=False) for this string-only pack schema.
function canonical(x){if(Array.isArray(x))return '['+x.map(canonical).join(', ')+']';if(x&&typeof x==='object')return '{'+Object.keys(x).sort().map(k=>JSON.stringify(k)+': '+canonical(x[k])).join(', ')+'}';return JSON.stringify(x);}
async function digest(x){if(!globalThis.crypto?.subtle)throw Error('Secure hashing is unavailable. Open the published HTTPS page or serve locally at localhost.');const b=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(canonical(x)));return Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('');}
const fields={intake:['product','supplier','purpose','data','geography','integrations','owner'],documents:['id','title','kind','version','source','text'],requirements:['id','title','kind','requirement','source','applicability','answer','notes']};
function keys(x,allowed){return x&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).sort().join('|')===[...allowed].sort().join('|');}
function text(v,max=4000){if(typeof v!=='string'||[...v].length>max)throw Error('Invalid text or field exceeds its length limit.');}
function validate(b){
 if(!keys(b,['intake','documents','requirements'])||!keys(b.intake,fields.intake))throw Error('Invalid pack fields. Load a workbench pack JSON.');
 Object.values(b.intake).forEach(v=>text(v));if(!b.intake.product.trim())throw Error('Product name is required.');
 for(const [field,limit] of [['documents',40],['requirements',50]]){
  if(!Array.isArray(b[field])||!b[field].length||b[field].length>limit)throw Error('Supply 1–'+limit+' '+field+'.');
  const seen=new Set();for(const item of b[field]){
   if(!keys(item,fields[field]))throw Error('Invalid '+field+' fields.');
   for(const [k,v] of Object.entries(item))text(v,k==='text'?30000:4000);
   if(!item.id.trim()||seen.has(item.id))throw Error('IDs must be unique and nonempty.');seen.add(item.id);
   if(field==='requirements'){
    if(!['applies','unknown','not_applicable'].includes(item.applicability)||!['yes','no','unknown'].includes(item.answer))throw Error('Invalid scope or declared answer.');
    if(item.applicability==='not_applicable'&&!item.notes.trim())throw Error('Explain why '+item.id+' is not applicable.');
   }
  }
 }
 if(new TextEncoder().encode(canonical(b)).length>180000)throw Error('Pack exceeds 180 KB. Use relevant excerpts.');return b;
}
function baseline(b){validate(b);return b.requirements.map(r=>{let status,rationale;
 if(r.applicability==='unknown'){status='applicability_review';rationale='Applicability is unresolved. Obtain a scoped determination before assessing compliance.';}
 else if(r.applicability==='not_applicable'){status='excluded';rationale='User-proposed exclusion; reviewer must confirm the stated rationale.';}
 else if(r.answer==='no'){status='gap';rationale='The declared answer reports a gap. This is not an independent document finding.';}
 else if(r.answer==='yes'){status='claim_only';rationale='A positive declaration is present. Supporting evidence has not been assessed.';}
 else{status='missing';rationale='No confirmed answer. Request relevant evidence.';}
 return {requirement_id:r.id,status,rationale,evidence:[],question:'Provide scoped evidence for: '+r.requirement,condition:'Resolve and document this requirement before the applicable procurement gate.'};
});}
async function validateFindings(b,value){validate(b);
 if(!keys(value,['pack_sha256','findings'])||value.pack_sha256!==await digest(b))throw Error('Findings do not match this working pack. Load the exact pack used for analysis.');
 const fs=value.findings;if(!Array.isArray(fs)||fs.length!==b.requirements.length)throw Error('Provide exactly one finding per requirement.');
 const reqs=new Map(b.requirements.map(r=>[r.id,r])),docs=new Map(b.documents.map(d=>[d.id,d])),seen=new Set();
 for(const f of fs){
  if(!keys(f,['requirement_id','status','rationale','evidence','question','condition'])||!reqs.has(f.requirement_id)||seen.has(f.requirement_id))throw Error('Unknown, duplicate or malformed finding.');seen.add(f.requirement_id);
  if(!['supported','partial','gap','missing','applicability_review','excluded','claim_only'].includes(f.status))throw Error('Invalid status.');
  ['rationale','question','condition'].forEach(k=>text(f[k],5000));
  if(!Array.isArray(f.evidence)||f.evidence.length>10)throw Error('Invalid evidence list.');
  for(const e of f.evidence){if(!keys(e,['document_id','quote'])||!docs.has(e.document_id))throw Error('Unknown cited document.');text(e.quote,3000);if(!e.quote.trim()||!docs.get(e.document_id).text.includes(e.quote))throw Error('Quotation not found verbatim in '+e.document_id+'.');}
  if(['supported','partial','gap'].includes(f.status)&&!f.evidence.length)throw Error('Substantive findings require exact quotations.');
  const r=reqs.get(f.requirement_id);if(r.applicability==='unknown'&&f.status!=='applicability_review')throw Error('AI cannot resolve unknown applicability.');
  if(r.applicability==='not_applicable'&&f.status!=='excluded')throw Error('Keep excluded requirements excluded.');
  if(r.applicability==='applies'&&f.status==='excluded')throw Error('AI cannot exclude an applicable requirement.');
 }return clone(fs);
}
function review(r,d){if(!keys(d,['requirement_id','reviewer','disposition','note'])||!r.findings.some(f=>f.requirement_id===d.requirement_id)||!['accepted','challenged'].includes(d.disposition))throw Error('Invalid review.');for(const k of ['reviewer','note']){text(d[k]);if(!d[k].trim())throw Error('Reviewer and rationale are required.');}
 // Null-prototype dictionaries avoid treating imported IDs as object properties.
 const history=Object.hasOwn(r.reviews,d.requirement_id)?r.reviews[d.requirement_id]:[];
 Object.defineProperty(r.reviews,d.requirement_id,{value:[...history,{...d,created:new Date().toISOString()}],writable:true,enumerable:true,configurable:true});return r;}
function decision(r,d){if(!keys(d,['decision','reviewer','rationale','conditions'])||!['defer','reject','conditional_approval'].includes(d.decision))throw Error('Invalid decision.');for(const k of ['reviewer','rationale','conditions'])text(d[k],5000);if(!d.reviewer.trim()||!d.rationale.trim())throw Error('Reviewer and rationale are required.');if(d.decision==='conditional_approval'){if(!d.conditions.trim())throw Error('Record explicit conditions and owners.');if(r.findings.some(f=>!Object.hasOwn(r.reviews,f.requirement_id)||r.reviews[f.requirement_id].at(-1)?.disposition!=='accepted'))throw Error('Review and accept every finding before conditional approval.');}r.decisions.push({...d,created:new Date().toISOString()});return r;}
const engine={canonical,digest,validate,baseline,validateFindings,review,decision};root.ProcurementEngine=engine;if(typeof module!=='undefined')module.exports=engine;
})(globalThis);
