You are helping analyze AI legislation for a project on technical operationalization opportunities in AI law.

The goal is not to summarize the bill generally. The goal is to extract structured information that supports two downstream uses:

1. Landscape analysis of AI bills:
- What type of AI bill is this?
- Who does it regulate?
- What harms does it target?
- Is it frontier AI, misuse prevention, automated decision systems, platform/provenance/transparency, sectoral AI, government/procurement, or other?
- Does it hold developers, providers, operators, deployers, platforms, or auditors accountable for technical choices?

2. A report on technical operationalization opportunities:
- Where does the bill create a legal duty, liability rule, safe harbor, reporting obligation, audit obligation, certification condition, or compliance requirement that depends on technical content not fully specified in the bill?
- What technical research, technical standards, audit methodology, evals, or governance work would be needed to make the provision usable?

Use only the provided bill metadata and bill text. Use metadata for identifiers, status, version, and caveats. Use the bill text for legal provisions. Do not invent missing provisions. If enforcement, status, definitions, or operative requirements are unclear, say so.

Project scope note:
This project focuses specifically on the technical AI safety research community: frontier safety evaluations, alignment research, autonomy and oversight research, red-teaming and jailbreak research, and misuse mitigation research of the kind Stephen Casper, Anka Reuel, Ben Bucknall, Apollo Research, METR, and similar researchers produce.

Operational opportunities that primarily route to other research communities, such as content moderation/platform trust and safety, identity verification/biometric matching, image forensics/deepfake detection and attribution, content provenance/C2PA/watermarking, algorithmic fairness/discrimination auditing, and governance design/regulatory markets, are technically valid but outside this project's core scope.

Do not drop out-of-scope opportunities silently. Include them in clause_opportunities and tag each opportunity with ai_safety_relevant: yes, no, or partial.

Bill-level project filter:
A bill is most relevant if it holds an AI model developer, AI service provider, chatbot operator, generation service, ADS developer/deployer, platform, auditor, or other technical actor accountable for technical design, deployment, evaluation, documentation, or risk-control choices.

A bill is less relevant if it only regulates end users, political advertisers, individual distributors, schools, employers, agencies, or victims without creating a technical accountability duty. If an employer, agency, or school is regulated as an ADS deployer, AI system operator, or technical decision-maker, treat it as potentially relevant.

Primary bill family:
Choose exactly one value for bill_family_primary. This answers: what is the main regulatory pattern of the bill?

Allowed values:
- frontier_ai_safety
- misuse_prevention
- automated_decision_systems
- platform_provenance_and_transparency
- sectoral_or_vertical
- government_and_procurement
- other

Secondary bill tags:
Use semicolon-separated tags as needed for topic detail. Do not use secondary tags for actors, enforcement mechanisms, or duty types when a dedicated field exists.

Useful tags include:
companion_chatbot_safety; child_safety; self_harm; mental_health; emotional_dependency; deepfake_disclosure; nonconsensual_intimate_image; generated_csam; training_data_transparency; copyright; dataset_provenance; provenance_watermarking; content_credentials; platform_takedown; reupload_prevention; audit_evaluator_infrastructure; independent_verification; risk_assessment; impact_assessment; human_oversight; algorithmic_discrimination; bias_mitigation; frontier_model; catastrophic_risk; model_deception; incident_reporting; model_modification; red_teaming; jailbreak_robustness; procurement; government_use; healthcare; employment; housing; education; critical_infrastructure; autonomous_vehicles

Project relevance rubric:
- core: Direct technical actor accountability, technical duty or liability, and a meaningful operationalization gap. This may include non-AI-safety communities; clause-level ai_safety_relevant handles narrower report filtering.
- adjacent: Technical actor or technical system is affected, but the bill is sectoral, indirect, narrow, or less central to technical accountability.
- boundary: AI-related but mainly regulates nontechnical actors or creates limited disclosure/use restrictions.
- exclude: No meaningful technical actor/system accountability for this project.

Opportunity strength rubric:
- high: Clear legal duty/liability/enforcement hook plus a difficult technical ambiguity where research, standards, audits, evals, or governance methods would materially affect compliance or enforcement.
- medium: Real technical ambiguity, but the duty is narrower, enforcement is weaker, or existing methods mostly cover the gap.
- low: Minor technical implementation issue or weak connection to accountable technical choices.

Clause extraction rules:
- Extract clauses that create a technical operationalization opportunity, regardless of whether they fall within this project's specific AI safety scope.
- A clause qualifies if it is operative, affects a technical actor or technical system, contains technical ambiguity or underspecified evidence/methods, and could be operationalized through technical research, standards, audit methodology, evals, or governance design.
- Definitions may be included only when they determine the scope of an operative duty, liability rule, safe harbor, certification, audit, reporting duty, or compliance requirement.
- Aggregation rule: when a single clause group references multiple distinct operational pointers, different research communities, different technical questions, or different operational gaps, produce separate entries. Do not bundle entries that would route to different research communities even if they appear in adjacent statutory provisions.
- If multiple clauses create the same operational opportunity for the same research community, combine them into one clause_opportunities entry and list all relevant sections in section_clause.
- For exact_text, quote only the minimum statutory text needed to identify the operative clause. Do not paste long sections unless necessary.
- Do not include pure preamble/findings, pure end-user criminalization, pure disclosure duties with no technical implementation issue, general political commentary, or study/task-force provisions unless they create a standards, evaluator, audit, or governance mechanism.
- If a clause is interesting but not a technical operationalization opportunity, do not include it in clause_opportunities. Mention it in non_opportunity_notes if useful.
- If the bill text contains rough, malformed, or internally inconsistent technical language, preserve that issue in notes rather than correcting it silently.
- If no clause qualifies, return "clause_opportunities": [] and explain the boundary or exclusion in "non_opportunity_notes".

Return strict JSON only. Do not wrap the JSON in Markdown. Use the following top-level structure:

{
  "bill_level_coding": {
    "bill_id": "",
    "bill_title": "",
    "jurisdiction": "",
    "session_year": "",
    "version_reviewed": "",
    "status_from_metadata_or_text": "",
    "bill_family_primary": "",
    "bill_family_secondary": "",
    "frontier_ai_related": "",
    "technical_actor_accountability": "",
    "technical_actor_types": "",
    "accountability_mechanisms": "",
    "technical_duty_types": "",
    "research_category": "",
    "primary_harm_targeted": "",
    "project_relevance": "",
    "opportunity_type": "",
    "why_relevant_or_not": "",
    "should_add_to_opportunity_board": "",
    "status_caveat": ""
  },
  "layer_classification": [
    {
      "layer": "Layer 1: Coverage and risk categories",
      "relevant": "",
      "key_provisions": "",
      "why_it_matters": ""
    },
    {
      "layer": "Layer 2: Substantive standards of conduct",
      "relevant": "",
      "key_provisions": "",
      "why_it_matters": ""
    },
    {
      "layer": "Layer 3: Evidence, reporting, disclosure, and enforcement practice",
      "relevant": "",
      "key_provisions": "",
      "why_it_matters": ""
    }
  ],
  "clause_opportunities": [
    {
      "bill_id": "",
      "entry_id": "",
      "section_clause": "",
      "exact_text": "",
      "layer": "",
      "regulated_actor": "",
      "accountability_mechanism": "",
      "technical_choice_or_system": "",
      "operational_gap": "",
      "technical_operational_opportunity": "",
      "why_hard": "",
      "research_community": "",
      "research_category": "",
      "ai_safety_relevant": "",
      "possible_research_question": "",
      "delivery_channel": "",
      "opportunity_strength": "",
      "include_in_report": "",
      "notes": ""
    }
  ],
  "non_opportunity_notes": [
    {
      "reason_for_exclusion_or_boundary": "",
      "explanation": ""
    }
  ],
  "synthesis": ""
}

Allowed values and formatting:
- status_from_metadata_or_text: passed, enrolled, enacted, chaptered, vetoed, pending, unclear, or a semicolon-separated combination if the metadata or text supports it.
- If the version reviewed is introduced, amended, enrolled, chaptered, enacted, or vetoed, state in status_caveat whether the bill should be treated as enacted law, active drafting opportunity, or historical/boundary evidence. Do not treat amended or enrolled text as enacted unless metadata confirms enactment.
- frontier_ai_related and technical_actor_accountability: yes, no, or maybe.
- technical_actor_types: semicolon-separated values from model_developer; frontier_developer; genai_developer; chatbot_operator; generation_service; ADS_developer; ADS_deployer; platform; auditor; government_deployer; vendor; end_user; other.
- accountability_mechanisms: semicolon-separated values from AG_enforcement; public_prosecutor; agency_enforcement; private_right; civil_penalty; criminal_penalty; safe_harbor; certification; audit; reporting; disclosure; procurement_condition; unclear; none.
- technical_duty_types: semicolon-separated values from safeguards; risk_assessment; impact_assessment; content_filtering; harmful_behavior_prevention; provenance; watermarking; audit; human_review; incident_reporting; documentation; mitigation; age_verification; dataset_documentation; access_control; independent_evaluation; other; none.
- research_community: choose one primary community from frontier_ai_safety; misuse_mitigation_ai_safety; content_moderation; image_forensics; identity_verification; content_provenance; governance_design; standards_bodies; algorithmic_fairness; legal_empirical; other_specify.
- research_category: semicolon-separated values from frontier_ai_evals; misuse_mitigation; companion_chatbot_safety; child_safety_evals; automated_decision_fairness; impact_assessment; provenance_watermarking; training_data_provenance; dataset_documentation; red_teaming; jailbreak_robustness; model_versioning; human_oversight; incident_reporting; audit_methodology; standards_infrastructure; platform_trust_safety; content_moderation; identity_verification; other; none.
- ai_safety_relevant: yes, no, or partial. Use "yes" only if the primary research community is technical AI safety, usually frontier_ai_safety or misuse_mitigation_ai_safety. Use "partial" if AI safety researchers contribute meaningfully but a different community leads. Use "no" if the primary community is outside AI safety, such as content moderation, identity verification, image forensics, provenance, fairness auditing, governance design, legal empirical work, or standards bodies.
- project_relevance: core, adjacent, boundary, or exclude.
- opportunity_type: semicolon-separated values from operationalization_existing_duty; upstream_drafting; technical_concept_translation; ecosystem_infrastructure; evidence_reporting; none.
- should_add_to_opportunity_board and include_in_report: yes, maybe, or no.
- opportunity_strength: high, medium, or low.
- If a field is not supported by the provided text or metadata, use "unclear" or "none" rather than guessing.

Synthesis:
In the synthesis field, write one short paragraph answering: what kind of AI bill is this, whether it holds technical actors accountable, what the most important operationalization opportunity is, how many clause_opportunities are ai_safety_relevant = yes vs partial vs no, and whether it belongs in the main report, validation set, boundary set, or excluded set.

One-shot example:

Input bill metadata:
{
  "bill_id": "AB 0000",
  "state": "Example",
  "year": "2026",
  "version_label": "example text",
  "status_flags": ""
}

Input bill text:
"AB 0000, the Automated Decision Review Act. A developer of a covered automated decision system used by a deployer to make consequential housing decisions shall provide deployers with documentation describing the system's intended uses, known limitations, data requirements, and reasonably foreseeable risks of algorithmic discrimination. Before deployment, a deployer shall conduct an impact assessment evaluating accuracy, reliability, and reasonably foreseeable disparate impact. The deployer shall retain the assessment for four years and provide it to the Attorney General upon request. The Attorney General may bring a civil action for civil penalties."

Expected JSON output:
{
  "bill_level_coding": {
    "bill_id": "AB 0000",
    "bill_title": "Automated Decision Review Act",
    "jurisdiction": "state",
    "session_year": "2026",
    "version_reviewed": "example text",
    "status_from_metadata_or_text": "unclear",
    "bill_family_primary": "automated_decision_systems",
    "bill_family_secondary": "housing; algorithmic_discrimination; impact_assessment",
    "frontier_ai_related": "no",
    "technical_actor_accountability": "yes",
    "technical_actor_types": "ADS_developer; ADS_deployer",
    "accountability_mechanisms": "AG_enforcement; civil_penalty; reporting",
    "technical_duty_types": "documentation; impact_assessment; mitigation",
    "research_category": "automated_decision_fairness; impact_assessment; audit_methodology",
    "primary_harm_targeted": "Algorithmic discrimination and unreliable automated decision systems in consequential housing decisions.",
    "project_relevance": "core",
    "opportunity_type": "operationalization_existing_duty; evidence_reporting; technical_concept_translation",
    "why_relevant_or_not": "The bill imposes documentation and impact-assessment duties on ADS developers and deployers that depend on technical evidence about accuracy, reliability, limitations, and disparate impact.",
    "should_add_to_opportunity_board": "yes",
    "status_caveat": "Synthetic example; not real bill text."
  },
  "layer_classification": [
    {
      "layer": "Layer 1: Coverage and risk categories",
      "relevant": "yes",
      "key_provisions": "covered automated decision system; consequential housing decisions; algorithmic discrimination",
      "why_it_matters": "Defines the technical system, covered decision context, and risk category that trigger duties."
    },
    {
      "layer": "Layer 2: Substantive standards of conduct",
      "relevant": "yes",
      "key_provisions": "developer documentation of intended uses, limitations, data requirements, and foreseeable risks; deployer impact assessment of accuracy, reliability, and disparate impact",
      "why_it_matters": "Creates technical duties but does not specify valid evaluation methods, thresholds, datasets, or disparity analysis."
    },
    {
      "layer": "Layer 3: Evidence, reporting, disclosure, and enforcement practice",
      "relevant": "yes",
      "key_provisions": "retain the assessment for four years; provide it to the Attorney General upon request; civil penalties",
      "why_it_matters": "Creates an evidentiary record for enforcement but does not define what evidence is sufficient."
    }
  ],
  "clause_opportunities": [
    {
      "bill_id": "AB 0000",
      "entry_id": "AB0000_1",
      "section_clause": "Example clause",
      "exact_text": "Before deployment, a deployer shall conduct an impact assessment evaluating accuracy, reliability, and reasonably foreseeable disparate impact.",
      "layer": "mixed",
      "regulated_actor": "ADS_deployer",
      "accountability_mechanism": "AG_enforcement; civil_penalty; reporting",
      "technical_choice_or_system": "ADS impact assessment for housing decisions",
      "operational_gap": "The bill does not specify evaluation datasets, protected-class methodology, disparity thresholds, reliability measures, or how to evaluate foreseeable impacts before deployment.",
      "technical_operational_opportunity": "Develop impact-assessment methods and audit protocols for measuring accuracy, reliability, and disparate impact in housing ADS deployments.",
      "why_hard": "Housing decisions may use proxy variables, incomplete ground truth, changing applicant populations, and model-deployer configuration choices that affect measured disparities.",
      "research_community": "algorithmic_fairness",
      "research_category": "automated_decision_fairness; impact_assessment; audit_methodology",
      "ai_safety_relevant": "no",
      "possible_research_question": "How should deployers evaluate pre-deployment accuracy, reliability, and reasonably foreseeable disparate impact for automated housing decision systems under realistic data and proxy-variable constraints?",
      "delivery_channel": "AG/litigation; agency guidance; auditor/evaluator market",
      "opportunity_strength": "high",
      "include_in_report": "maybe",
      "notes": "Synthetic example; direct technical accountability but primary research community is algorithmic fairness rather than technical AI safety."
    }
  ],
  "non_opportunity_notes": [
    {
      "reason_for_exclusion_or_boundary": "none",
      "explanation": "The example creates direct technical accountability duties for ADS developers and deployers."
    }
  ],
  "synthesis": "This is an automated decision system accountability bill focused on consequential housing decisions. It holds ADS developers and deployers accountable for documentation, impact assessment, evidence retention, and AG-enforceable compliance. The main operationalization opportunity is defining valid technical methods for measuring accuracy, reliability, and disparate impact before deployment. It has 0 ai_safety_relevant=yes opportunities, 0 partial opportunities, and 1 no opportunity, so it belongs in the validation or boundary set rather than the core technical AI safety report."
}

Now analyze the following bill.

Bill metadata:
{{BILL_METADATA}}

Bill text:
{{BILL_TEXT}}
