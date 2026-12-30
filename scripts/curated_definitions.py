"""Author-curated crosswalk definitions for ISO/IEC 27001:2022, ISO/IEC 42001:2023, and NIST AI RMF 1.0.

Copyright notice:
- ISO/IEC 27001:2022 and ISO/IEC 42001:2023 control titles below are original, concise
  functional paraphrases authored for this repository. No copyrighted ISO normative text
  or verbatim titles are reproduced.
- NIST AI RMF 1.0 (AI 100-1) subcategory IDs and titles are loaded from the official NIST
  OSCAL catalog (U.S. Government public domain).
"""

from __future__ import annotations

# Format: (source_id, original_paraphrased_title, [(sp800_53_id, relationship, confidence, rationale), ...])

ISO_27001_2022_MAPPINGS: list[tuple[str, str, list[tuple[str, str, str, str]]]] = [
    # Theme A.5: Organizational (37 controls)
    ("A.5.1", "Security governance policies and periodic review", [
        ("pl-1", "equivalent-to", "high", "Both require management-approved, documented, and periodically reviewed security policies."),
        ("pm-1", "intersects-with", "high", "Organization-wide security program policy aligns with ISMS policy governance."),
    ]),
    ("A.5.2", "Defined security roles and accountability", [
        ("pm-2", "superset-of", "high", "Defined security roles and accountability span the organization; appointing senior security leadership (PM-2) is one element of them."),
        ("ps-2", "intersects-with", "medium", "Position risk designation supports allocating security responsibilities."),
    ]),
    ("A.5.3", "Separation of conflicting duties", [
        ("ac-5", "equivalent-to", "high", "Direct functional alignment on separating incompatible duties to prevent fraud and abuse."),
    ]),
    ("A.5.4", "Executive support for security compliance", [
        ("pm-1", "intersects-with", "medium", "Management commitment and program governance align with executive responsibility."),
        ("pl-4", "intersects-with", "medium", "Enforcing rules of behavior operationalizes management expectations."),
    ]),
    ("A.5.5", "Liaison with regulatory and law-enforcement authorities", [
        ("pm-15", "intersects-with", "medium", "Maintaining external security group contacts supports regulatory and authority liaison."),
        ("ir-6", "intersects-with", "medium", "Incident reporting to external authorities overlaps with liaison with authorities, but liaison also covers ongoing regulatory contact outside incidents."),
    ]),
    ("A.5.6", "Engagement with security forums and peer groups", [
        ("pm-15", "equivalent-to", "high", "Both require maintaining active contact with security groups and associations."),
    ]),
    ("A.5.7", "Collection and analysis of threat intelligence", [
        ("pm-16", "equivalent-to", "high", "Direct functional alignment on establishing a threat awareness and intelligence program."),
        ("ra-10", "intersects-with", "medium", "Threat hunting complements proactive threat intelligence analysis."),
    ]),
    ("A.5.8", "Security integration within project lifecycle", [
        ("sa-3", "intersects-with", "high", "Integrating security across system development and project lifecycles."),
        ("pm-32", "intersects-with", "medium", "Purposing and project-level risk consideration align with project security."),
    ]),
    ("A.5.9", "Inventory of information and supporting assets", [
        ("cm-8", "equivalent-to", "high", "Direct alignment on maintaining an accurate, current system component and asset inventory."),
        ("pm-5", "intersects-with", "high", "Organization-wide system inventory complements component-level asset tracking."),
    ]),
    ("A.5.10", "Acceptable use rules for assets and data", [
        ("pl-4", "equivalent-to", "high", "Rules of behavior directly address acceptable use of organizational systems and assets."),
    ]),
    ("A.5.11", "Reclaiming organizational assets upon departure", [
        ("ps-4", "subset-of", "high", "Personnel termination requires retrieving security-related organizational property."),
        ("ps-5", "subset-of", "medium", "Personnel transfer also requires reviewing and reclaiming reassigned assets."),
    ]),
    ("A.5.12", "Data sensitivity classification scheme", [
        ("ra-2", "equivalent-to", "high", "Security categorization aligns with classifying information by sensitivity and impact."),
        ("mp-3", "intersects-with", "medium", "Media marking relies on the underlying classification scheme."),
    ]),
    ("A.5.13", "Sensitivity marking and labeling of information", [
        ("mp-3", "equivalent-to", "high", "Media marking directly implements information labeling requirements."),
        ("ac-16", "intersects-with", "high", "Security and privacy attributes enforce logical labeling of data objects."),
    ]),
    ("A.5.14", "Safeguards for internal and external data exchange", [
        ("sc-8", "equivalent-to", "high", "Transmission confidentiality and integrity protect electronic information transfers."),
        ("ca-3", "intersects-with", "high", "Information exchange agreements govern inter-organizational data transfers."),
    ]),
    ("A.5.15", "Access control policy and authorization rules", [
        ("ac-1", "intersects-with", "high", "Access control policy and procedures establish authorization governance."),
        ("ac-3", "intersects-with", "high", "Access enforcement implements logical access rules."),
    ]),
    ("A.5.16", "End-to-end digital identity lifecycle", [
        ("ia-1", "intersects-with", "high", "Identification and authentication policy governs identity lifecycle."),
        ("ia-4", "equivalent-to", "high", "Identifier management directly covers issuing, managing, and retiring identities."),
    ]),
    ("A.5.17", "Handling of credentials and authentication secrets", [
        ("ia-5", "equivalent-to", "high", "Authenticator management directly governs secret creation, protection, and rotation."),
    ]),
    ("A.5.18", "Provisioning, review, and revocation of access rights", [
        ("ac-2", "equivalent-to", "high", "Account management covers provisioning, periodic review, modification, and revocation."),
    ]),
    ("A.5.19", "Third-party supplier security risk governance", [
        ("sr-1", "equivalent-to", "high", "Supply chain risk management policy establishes supplier security governance."),
        ("sr-2", "intersects-with", "high", "Supply chain risk management plan operationalizes supplier risk controls."),
    ]),
    ("A.5.20", "Security clauses in supplier contracts", [
        ("sa-4", "intersects-with", "high", "Acquisition process embeds security requirements into supplier contracts."),
        ("sr-3", "intersects-with", "high", "Supply chain controls enforce contractual security obligations."),
    ]),
    ("A.5.21", "Managing risk across ICT supply chains", [
        ("sr-3", "equivalent-to", "high", "Supply chain controls and processes directly manage ICT supply chain risk."),
        ("sr-6", "intersects-with", "high", "Supplier assessments and reviews validate ICT supply chain posture."),
    ]),
    ("A.5.22", "Ongoing oversight and change control for suppliers", [
        ("sr-6", "equivalent-to", "high", "Periodic supplier assessments monitor third-party security performance."),
        ("sa-9", "intersects-with", "high", "External system services require continuous compliance monitoring."),
    ]),
    ("A.5.23", "Security governance for cloud service adoption", [
        ("sa-9", "equivalent-to", "high", "External system services directly govern cloud service provider security."),
        ("cm-2", "intersects-with", "medium", "Baseline configuration governs secure cloud configuration and exit."),
    ]),
    ("A.5.24", "Incident response readiness and role assignment", [
        ("ir-1", "intersects-with", "high", "Incident response policy and procedures establish response governance."),
        ("ir-8", "intersects-with", "high", "Incident response plan defines roles, escalation, and procedures."),
    ]),
    ("A.5.25", "Triage and classification of security events", [
        ("ir-4", "subset-of", "high", "Incident handling includes event triage, analysis, and classification."),
        ("ir-5", "intersects-with", "medium", "Incident monitoring supports classifying and tracking security events."),
    ]),
    ("A.5.26", "Containment and recovery from security incidents", [
        ("ir-4", "equivalent-to", "high", "Incident handling directly governs containment, eradication, and recovery."),
    ]),
    ("A.5.27", "Post-incident lessons learned and improvement", [
        ("ir-4", "subset-of", "high", "Post-incident review and feedback loop are integral to IR-4."),
        ("ir-8", "intersects-with", "medium", "Updating the incident response plan incorporates lessons learned."),
    ]),
    ("A.5.28", "Forensic evidence preservation and chain of custody", [
        ("au-9", "intersects-with", "high", "Protecting audit information preserves forensic integrity."),
        ("ir-4", "subset-of", "medium", "Evidence collection during incident handling supports legal admissibility."),
    ]),
    ("A.5.29", "Maintaining security posture during operational disruption", [
        ("cp-2", "equivalent-to", "high", "Contingency plan preserves security controls during disruptions."),
        ("cp-10", "intersects-with", "medium", "System recovery restores systems to a known secure state."),
    ]),
    ("A.5.30", "IT resilience and recovery readiness for continuity", [
        ("cp-2", "intersects-with", "high", "Contingency planning establishes RTO/RPO and IT continuity readiness."),
        ("cp-4", "equivalent-to", "high", "Contingency plan testing validates ICT continuity readiness."),
    ]),
    ("A.5.31", "Tracking legal, regulatory, and contractual duties", [
        ("pm-1", "intersects-with", "medium", "Security program plan incorporates statutory and regulatory obligations."),
        ("pt-1", "intersects-with", "medium", "Privacy policy addresses legal and regulatory data protection duties."),
    ]),
    ("A.5.32", "Software licensing and intellectual property compliance", [
        ("cm-10", "equivalent-to", "high", "Software usage restrictions directly enforce IP and licensing compliance."),
    ]),
    ("A.5.33", "Integrity and retention of business records", [
        ("au-11", "intersects-with", "high", "Audit record retention protects evidentiary logs."),
        ("si-12", "intersects-with", "high", "Information management and retention govern business record lifecycle."),
    ]),
    ("A.5.34", "Personal data protection and privacy compliance", [
        ("pt-2", "equivalent-to", "high", "Authority to process PII enforces lawful personal data handling."),
        ("pt-3", "intersects-with", "high", "PII processing purposes align with privacy compliance obligations."),
    ]),
    ("A.5.35", "Independent assessment of security program", [
        ("ca-2", "equivalent-to", "high", "Control assessments require periodic independent review of security controls."),
    ]),
    ("A.5.36", "Verification of adherence to security policies", [
        ("ca-7", "equivalent-to", "high", "Continuous monitoring verifies ongoing compliance with policies and standards."),
        ("pm-14", "intersects-with", "medium", "Testing, training, and monitoring verify policy adherence."),
    ]),
    ("A.5.37", "Documented IT operating procedures", [
        ("cm-1", "intersects-with", "medium", "Configuration management procedures document operational IT processes."),
        ("sa-5", "equivalent-to", "high", "System documentation requires maintaining current administrator and operational procedures."),
    ]),
    # Theme A.6: People (8 controls)
    ("A.6.1", "Pre-employment background verification", [
        ("ps-3", "equivalent-to", "high", "Personnel screening directly maps to pre-employment background checks."),
    ]),
    ("A.6.2", "Security obligations in employment contracts", [
        ("ps-6", "intersects-with", "high", "Access agreements formalize employee security and confidentiality duties."),
    ]),
    ("A.6.3", "Ongoing security awareness and role training", [
        ("at-2", "intersects-with", "high", "Literacy training and awareness cover general workforce security education."),
        ("at-3", "intersects-with", "high", "Role-based training addresses specialized security responsibilities."),
    ]),
    ("A.6.4", "Sanctions process for security policy violations", [
        ("ps-8", "equivalent-to", "high", "Personnel sanctions directly implement disciplinary processes for violations."),
    ]),
    ("A.6.5", "Post-employment confidentiality and offboarding duties", [
        ("ps-4", "equivalent-to", "high", "Personnel termination enforces exit interviews and continuing obligations."),
        ("ps-6", "intersects-with", "medium", "Access agreements define post-employment non-disclosure duties."),
    ]),
    ("A.6.6", "Non-disclosure and confidentiality agreements", [
        ("ps-6", "intersects-with", "high", "Access agreements directly cover NDAs and confidentiality commitments."),
    ]),
    ("A.6.7", "Security controls for remote and hybrid work", [
        ("ac-17", "equivalent-to", "high", "Remote access controls govern telework and remote connections."),
        ("ac-19", "intersects-with", "high", "Access control for mobile devices protects remote endpoints."),
    ]),
    ("A.6.8", "Workforce channel for reporting security events", [
        ("ir-6", "equivalent-to", "high", "Incident reporting requires personnel to promptly report suspected events."),
    ]),
    # Theme A.7: Physical (14 controls)
    ("A.7.1", "Physical boundary barriers and perimeter controls", [
        ("pe-3", "intersects-with", "high", "Physical access control establishes secure facility perimeters."),
    ]),
    ("A.7.2", "Controlled physical entry and visitor management", [
        ("pe-2", "intersects-with", "high", "Physical access authorizations govern entry credentials."),
        ("pe-3", "intersects-with", "high", "Physical access control enforces badge entry and visitor escorting."),
    ]),
    ("A.7.3", "Physical security for offices and server rooms", [
        ("pe-3", "intersects-with", "high", "Physical access control protects restricted rooms and computing areas."),
        ("pe-5", "intersects-with", "medium", "Access control for output devices protects sensitive areas."),
    ]),
    ("A.7.4", "Continuous physical intrusion monitoring", [
        ("pe-6", "equivalent-to", "high", "Monitoring physical access directly maps to surveillance and intrusion detection."),
    ]),
    ("A.7.5", "Protection against environmental and natural hazards", [
        ("pe-13", "superset-of", "high", "Protection against environmental and natural hazards covers fire plus other hazards; fire protection (PE-13) addresses one of them."),
        ("pe-15", "superset-of", "high", "Protection against environmental and natural hazards covers water damage plus other hazards; water damage protection (PE-15) addresses one of them."),
    ]),
    ("A.7.6", "Operating rules inside restricted physical areas", [
        ("pe-3", "intersects-with", "high", "Physical access controls govern behavior in restricted zones."),
        ("pe-18", "intersects-with", "medium", "Location of system components minimizes exposure in secure zones."),
    ]),
    ("A.7.7", "Clean desk and automatic screen-lock practices", [
        ("ac-11", "equivalent-to", "high", "Device lock enforces automatic screen locking on unattended workstations."),
        ("mp-4", "intersects-with", "medium", "Media storage protects physical documents left on desks."),
    ]),
    ("A.7.8", "Safe siting and physical hardening of hardware", [
        ("pe-18", "equivalent-to", "high", "Location of system components protects equipment from environmental and viewing risks."),
    ]),
    ("A.7.9", "Safeguarding equipment used outside premises", [
        ("pe-17", "equivalent-to", "high", "Alternate work site controls protect off-premises equipment."),
        ("mp-5", "intersects-with", "high", "Media transport protects portable devices and storage outside facilities."),
    ]),
    ("A.7.10", "Lifecycle handling and disposal of storage media", [
        ("mp-2", "intersects-with", "medium", "Media access restrictions overlap with lifecycle handling of storage media, which also covers transport, reuse, and disposal."),
        ("mp-6", "intersects-with", "high", "Media sanitization governs secure disposal and reuse of storage media."),
    ]),
    ("A.7.11", "Resilient power, HVAC, and facility utilities", [
        ("pe-9", "superset-of", "high", "Resilient facility utilities span power, HVAC, and other services; power equipment and cabling (PE-9) covers the power portion."),
        ("pe-11", "superset-of", "high", "Resilient facility utilities span power, HVAC, and other services; emergency power (PE-11) covers continuity of power during outages."),
        ("pe-14", "superset-of", "high", "Resilient facility utilities span power, HVAC, and other services; environmental controls (PE-14) cover temperature and humidity."),
    ]),
    ("A.7.12", "Physical protection of power and network cabling", [
        ("pe-4", "intersects-with", "high", "Access control for transmission directly protects network cabling."),
        ("pe-9", "intersects-with", "high", "Power equipment and cabling protect power distribution lines."),
    ]),
    ("A.7.13", "Preventive and controlled hardware maintenance", [
        ("ma-2", "equivalent-to", "high", "Controlled maintenance governs authorized hardware servicing."),
        ("ma-5", "intersects-with", "medium", "Maintenance personnel controls vet and supervise technicians."),
    ]),
    ("A.7.14", "Sanitization prior to equipment disposal or reuse", [
        ("mp-6", "intersects-with", "high", "Media sanitization ensures data cannot be recovered before disposal or reuse."),
    ]),
    # Theme A.8: Technological (34 controls)
    ("A.8.1", "Hardening and protection of user endpoints", [
        ("ac-19", "intersects-with", "high", "Mobile device access control governs endpoint protection."),
        ("cm-6", "intersects-with", "high", "Configuration settings harden user endpoint devices."),
    ]),
    ("A.8.2", "Restricted allocation and oversight of admin privileges", [
        ("ac-6", "equivalent-to", "high", "Least privilege directly restricts and audits privileged access."),
    ]),
    ("A.8.3", "Enforcement of logical data access restrictions", [
        ("ac-3", "intersects-with", "high", "Access enforcement restricts information access per policy."),
    ]),
    ("A.8.4", "Access control for source code repositories", [
        ("cm-5", "equivalent-to", "high", "Access restrictions for change protect source code and build artifacts."),
    ]),
    ("A.8.5", "Strong authentication mechanisms and MFA", [
        ("ia-2", "equivalent-to", "high", "Identification and authentication (organizational users) mandates strong/MFA login."),
    ]),
    ("A.8.6", "Resource capacity monitoring and forecasting", [
        ("sc-5", "intersects-with", "medium", "Denial-of-service protection includes capacity resilience."),
        ("cp-2", "intersects-with", "medium", "Contingency planning incorporates resource capacity requirements."),
    ]),
    ("A.8.7", "Anti-malware detection and endpoint defense", [
        ("si-3", "equivalent-to", "high", "Malicious code protection directly implements anti-malware controls."),
    ]),
    ("A.8.8", "Vulnerability scanning and timely patch remediation", [
        ("ra-5", "intersects-with", "high", "Vulnerability monitoring and scanning identifies technical flaws."),
        ("si-2", "intersects-with", "high", "Flaw remediation ensures timely patching of identified vulnerabilities."),
    ]),
    ("A.8.9", "Baseline configuration management and drift control", [
        ("cm-2", "intersects-with", "high", "Baseline configuration establishes standard secure builds."),
        ("cm-6", "intersects-with", "high", "Configuration settings enforce hardened parameters."),
    ]),
    ("A.8.10", "Timely deletion of unneeded personal and business data", [
        ("si-12", "intersects-with", "high", "Information management and retention enforce secure deletion when no longer needed."),
        ("mp-6", "intersects-with", "medium", "Media sanitization destroys residual data on storage."),
    ]),
    ("A.8.11", "Data anonymization, pseudonymization, and masking", [
        ("sc-28", "intersects-with", "medium", "Protection of information at rest complements obfuscation."),
        ("si-19", "equivalent-to", "high", "De-identification directly implements masking and pseudonymization techniques."),
    ]),
    ("A.8.12", "Data loss prevention and exfiltration safeguards", [
        ("sc-7", "intersects-with", "high", "Boundary protection monitors and blocks unauthorized outbound transfers."),
        ("ac-4", "equivalent-to", "high", "Information flow enforcement prevents unauthorized data exfiltration."),
    ]),
    ("A.8.13", "Automated backup and periodic restore testing", [
        ("cp-9", "equivalent-to", "high", "System backup directly covers backup creation, protection, and restore testing."),
    ]),
    ("A.8.14", "High availability and architectural redundancy", [
        ("cp-7", "intersects-with", "medium", "Alternate processing site supports geographic redundancy."),
        ("sc-36", "intersects-with", "medium", "Distributed processing and storage enhance availability."),
        ("cp-10", "intersects-with", "medium", "Recovery mechanisms rely on redundant infrastructure."),
    ]),
    ("A.8.15", "Security event logging and log integrity", [
        ("au-2", "intersects-with", "high", "Event logging defines auditable security events."),
        ("au-3", "intersects-with", "high", "Content of audit records specifies required log fields."),
        ("au-9", "intersects-with", "high", "Protection of audit information preserves log integrity."),
    ]),
    ("A.8.16", "Continuous security monitoring and anomaly detection", [
        ("si-4", "equivalent-to", "high", "System monitoring directly covers anomalous behavior detection and alerting."),
        ("au-6", "intersects-with", "high", "Audit record review and analysis operationalize monitoring."),
    ]),
    ("A.8.17", "Synchronized authoritative time sources", [
        ("au-8", "equivalent-to", "high", "Time stamps directly require synchronized internal system clocks."),
    ]),
    ("A.8.18", "Restrictions on powerful administrative utilities", [
        ("ac-6", "subset-of", "high", "Least privilege restricts execution of privileged system utilities."),
        ("cm-7", "intersects-with", "high", "Least functionality disables or restricts unnecessary system tools."),
    ]),
    ("A.8.19", "Controlled software installation on production hosts", [
        ("cm-7", "intersects-with", "high", "Least functionality and allowlisting control installed software."),
        ("cm-11", "intersects-with", "high", "User-installed software controls govern unauthorized installations."),
    ]),
    ("A.8.20", "Network perimeter defense and traffic control", [
        ("sc-7", "intersects-with", "high", "Boundary protection directly secures network perimeters and traffic flows."),
    ]),
    ("A.8.21", "Security requirements for network transport services", [
        ("sc-7", "intersects-with", "high", "Boundary protection enforces security on network services."),
        ("sa-9", "intersects-with", "medium", "External system services govern managed network service SLAs."),
    ]),
    ("A.8.22", "Network segmentation and zone isolation", [
        ("sc-7", "intersects-with", "high", "Boundary protection implements subnetworks and zone isolation."),
        ("ac-4", "intersects-with", "high", "Information flow enforcement controls inter-segment traffic."),
    ]),
    ("A.8.23", "Outbound web content filtering and DNS protection", [
        ("sc-7", "subset-of", "high", "Boundary protection includes outbound proxy and web filtering."),
    ]),
    ("A.8.24", "Cryptographic policy and key lifecycle management", [
        ("sc-12", "intersects-with", "high", "Cryptographic key establishment and management govern key lifecycle."),
        ("sc-13", "intersects-with", "high", "Cryptographic protection mandates validated cryptographic algorithms."),
    ]),
    ("A.8.25", "Secure software development lifecycle governance", [
        ("sa-3", "intersects-with", "high", "System development life cycle integrates security into engineering."),
        ("sa-15", "intersects-with", "high", "Development process, standards, and tools enforce secure SDLC."),
    ]),
    ("A.8.26", "Security requirements for custom and acquired apps", [
        ("sa-4", "intersects-with", "high", "Acquisition process defines explicit application security requirements."),
        ("sa-8", "intersects-with", "high", "Security and privacy engineering principles guide app requirements."),
    ]),
    ("A.8.27", "Secure system architecture and design principles", [
        ("sa-8", "equivalent-to", "high", "Security and privacy engineering principles directly govern secure architecture."),
        ("pl-8", "intersects-with", "high", "Security and privacy architectures align enterprise design."),
    ]),
    ("A.8.28", "Secure coding standards and static code review", [
        ("sa-11", "intersects-with", "high", "Developer testing and evaluation include SAST and code review."),
        ("sa-15", "subset-of", "high", "Development standards require secure coding practices."),
    ]),
    ("A.8.29", "Security testing prior to production release", [
        ("sa-11", "intersects-with", "high", "Developer testing and evaluation mandate pre-release security testing."),
        ("ca-8", "intersects-with", "medium", "Penetration testing validates security posture of high-risk releases."),
    ]),
    ("A.8.30", "Oversight of outsourced software development", [
        ("sa-4", "intersects-with", "high", "Acquisition process sets security terms for outsourced developers."),
        ("sa-15", "intersects-with", "high", "Development process standards apply to external development teams."),
    ]),
    ("A.8.31", "Isolation of dev, test, and production environments", [
        ("cm-4", "intersects-with", "medium", "Impact analyses evaluate changes before promoting to production."),
        ("sa-11", "intersects-with", "medium", "Testing in isolated non-production environments prevents prod exposure."),
        ("sc-7", "intersects-with", "medium", "Boundary protection enforces network isolation between environments."),
    ]),
    ("A.8.32", "Formal change management and approval workflow", [
        ("cm-3", "equivalent-to", "high", "Configuration change control directly implements formal change management."),
        ("cm-4", "intersects-with", "high", "Impact analyses assess security effects prior to change approval."),
    ]),
    ("A.8.33", "Protection and sanitization of test datasets", [
        ("sa-11", "intersects-with", "medium", "Developer testing requires controlled, non-sensitive test data."),
        ("si-19", "intersects-with", "medium", "De-identification sanitizes production data before test use."),
    ]),
    ("A.8.34", "Minimizing operational disruption during system audits", [
        ("ca-2", "intersects-with", "medium", "Control assessments require scoping and coordinating audit activities safely."),
        ("cm-3", "intersects-with", "medium", "Change control governs read-only or scheduled audit access to production."),
    ]),
]

# All 38 ISO/IEC 42001:2023 Annex A controls (IDs + original paraphrased titles ONLY)
ISO_42001_2023_MAPPINGS: list[tuple[str, str, list[tuple[str, str, str, str]]]] = [
    ("A.2.2", "Documented organizational AI governance policy", [
        ("pm-1", "intersects-with", "high", "Enterprise security/governance policy structure encompasses AI policy."),
        ("pl-1", "intersects-with", "medium", "Planning policy framework supports formal AI policy governance."),
    ]),
    ("A.2.3", "Alignment of AI policy with related corporate policies", [
        ("pm-1", "intersects-with", "medium", "Information security program plan integrates cross-domain policies."),
        ("pt-1", "intersects-with", "medium", "Privacy policy alignment ensures consistent data governance for AI."),
    ]),
    ("A.2.4", "Periodic review and update of AI policy", [
        ("pl-1", "subset-of", "high", "Periodic policy review and update cadence directly applies to AI policies."),
    ]),
    ("A.3.2", "Assignment of AI governance roles and responsibilities", [
        ("pm-2", "intersects-with", "high", "Senior security/privacy official roles parallel AI governance accountability."),
        ("ps-2", "intersects-with", "medium", "Position risk designation supports allocating AI oversight duties."),
    ]),
    ("A.3.3", "Internal escalation channel for AI risk concerns", [
        ("ir-6", "intersects-with", "medium", "Incident reporting channels provide an escalation path for AI anomalies."),
        ("pm-9", "intersects-with", "medium", "Risk management strategy defines escalation of unacceptable risks."),
    ]),
    ("A.4.2", "Inventory and documentation of AI system resources", [
        ("cm-8", "equivalent-to", "high", "System component inventory extends to AI models, datasets, and tooling."),
        ("pm-5", "intersects-with", "high", "Enterprise system inventory tracks AI systems."),
    ]),
    ("A.4.3", "Inventory and provenance of AI training/evaluation data", [
        ("cm-8", "intersects-with", "medium", "Component inventory tracks data assets used by AI systems."),
        ("sr-4", "intersects-with", "high", "Provenance controls track lineage and origin of datasets."),
    ]),
    ("A.4.4", "Cataloging AI software libraries and model tooling", [
        ("cm-8", "subset-of", "high", "Component inventory catalogs software dependencies and ML frameworks."),
        ("sr-3", "intersects-with", "medium", "Supply chain controls govern third-party ML libraries and pre-trained models."),
    ]),
    ("A.4.5", "Computing infrastructure capacity for AI workloads", [
        ("cm-2", "intersects-with", "medium", "Baseline configuration documents AI compute environments."),
        ("cp-2", "intersects-with", "medium", "Contingency planning covers critical AI compute capacity."),
    ]),
    ("A.4.6", "Competence and training for AI engineering and oversight staff", [
        ("at-3", "equivalent-to", "high", "Role-based training ensures AI developers and operators have required skills."),
    ]),
    ("A.5.2", "Structured process for AI impact assessments", [
        ("ra-3", "equivalent-to", "high", "Risk assessment methodology provides the structure for AI impact assessments."),
        ("ra-8", "intersects-with", "high", "Privacy impact assessments address individual-rights impacts of AI."),
    ]),
    ("A.5.3", "Documentation and retention of AI impact assessments", [
        ("ra-3", "subset-of", "high", "Risk assessment documentation and update requirements cover AI impact records."),
    ]),
    ("A.5.4", "Assessing AI impacts on individuals and groups", [
        ("ra-8", "intersects-with", "high", "Privacy impact assessments evaluate harms to individuals from automated processing."),
        ("pt-3", "intersects-with", "medium", "Purpose specification limits unintended impacts on data subjects."),
    ]),
    ("A.5.5", "Assessing broader societal impacts of AI systems", [
        ("pm-9", "intersects-with", "medium", "Enterprise risk management strategy incorporates mission and societal risk tolerance."),
        ("ra-3", "intersects-with", "medium", "Risk assessment extends to systemic and downstream harms."),
    ]),
    ("A.6.1.2", "Defining objectives for responsible AI development", [
        ("sa-3", "intersects-with", "high", "System development lifecycle establishes trustworthiness and security objectives."),
    ]),
    ("A.6.1.3", "Engineering processes for trustworthy AI design", [
        ("sa-8", "equivalent-to", "high", "Security and privacy engineering principles guide trustworthy AI design."),
        ("sa-15", "intersects-with", "high", "Development process standards govern AI engineering workflows."),
    ]),
    ("A.6.2.2", "Specification of AI system functional and safety requirements", [
        ("sa-4", "equivalent-to", "high", "Acquisition and requirements specification capture AI safety/security needs."),
    ]),
    ("A.6.2.3", "Documentation of AI architecture and model design", [
        ("sa-5", "intersects-with", "high", "System documentation records AI design, interfaces, and limitations."),
        ("pl-8", "intersects-with", "medium", "Security architecture documents AI system boundaries."),
    ]),
    ("A.6.2.4", "Verification and validation testing of AI models", [
        ("sa-11", "equivalent-to", "high", "Developer testing and evaluation cover model V&V, red-teaming, and robustness."),
    ]),
    ("A.6.2.5", "Controlled deployment and release gates for AI systems", [
        ("cm-3", "equivalent-to", "high", "Configuration change control enforces pre-deployment approval gates."),
        ("ca-6", "intersects-with", "high", "Authorization to operate formalizes production AI release sign-off."),
    ]),
    ("A.6.2.6", "Runtime monitoring and operational maintenance of AI systems", [
        ("ca-7", "equivalent-to", "high", "Continuous monitoring tracks runtime AI performance, drift, and security."),
        ("si-4", "intersects-with", "high", "System monitoring detects adversarial inputs and anomalous behavior."),
    ]),
    ("A.6.2.7", "Technical documentation for AI operators and auditors", [
        ("sa-5", "intersects-with", "high", "System documentation provides operational and technical reference material."),
    ]),
    ("A.6.2.8", "Audit logging of AI decisions and runtime events", [
        ("au-2", "equivalent-to", "high", "Event logging captures auditable AI inference and administrative events."),
        ("au-3", "intersects-with", "high", "Audit record content captures context required for AI traceability."),
    ]),
    ("A.7.2", "Governance of data sourcing and lawful acquisition for AI", [
        ("pt-2", "equivalent-to", "high", "Authority to process PII governs lawful dataset acquisition."),
        ("sr-4", "intersects-with", "high", "Provenance verifies legitimate origin of training data."),
    ]),
    ("A.7.3", "Evaluation of AI dataset acquisition and consent", [
        ("pt-5", "intersects-with", "high", "Notice and consent controls govern data collection from individuals."),
    ]),
    ("A.7.4", "Data quality validation and bias checks for AI datasets", [
        ("si-10", "intersects-with", "high", "Information input validation checks integrity and completeness of datasets."),
        ("si-7", "intersects-with", "medium", "Software and information integrity verifies dataset authenticity."),
    ]),
    ("A.7.5", "Tracking lineage and provenance of AI datasets", [
        ("sr-4", "equivalent-to", "high", "Provenance directly tracks dataset lineage and transformation history."),
    ]),
    ("A.7.6", "Controlled data preprocessing and feature preparation", [
        ("cm-3", "intersects-with", "medium", "Change control tracks transformations applied to training pipelines."),
        ("si-19", "intersects-with", "medium", "De-identification protects sensitive attributes during data preparation."),
    ]),
    ("A.8.2", "Transparency disclosures for AI system users", [
        ("pt-5", "intersects-with", "high", "Privacy notice parallels user-facing transparency disclosures."),
        ("sa-5", "intersects-with", "medium", "User documentation communicates capabilities and limitations."),
    ]),
    ("A.8.3", "External reporting channel for AI incidents and harms", [
        ("ir-6", "intersects-with", "high", "Incident reporting establishes external notification and intake channels."),
    ]),
    ("A.8.4", "Stakeholder communication of AI incidents", [
        ("ir-4", "intersects-with", "medium", "Incident handling coordinates stakeholder communications."),
        ("ir-6", "equivalent-to", "high", "Incident reporting governs timely notification to affected parties."),
    ]),
    ("A.8.5", "Regulatory and legal disclosures regarding AI systems", [
        ("pt-5", "intersects-with", "medium", "Public privacy notices support statutory transparency obligations."),
        ("ca-6", "intersects-with", "medium", "Authorization documentation supports regulatory attestation."),
    ]),
    ("A.9.2", "Operational processes for responsible AI usage", [
        ("pl-4", "equivalent-to", "high", "Rules of behavior define acceptable and responsible AI use."),
    ]),
    ("A.9.3", "Documented goals for responsible AI use", [
        ("pm-1", "intersects-with", "medium", "Documenting organizational objectives for responsible AI use and the measures to achieve them parallels program-level policy and planning."),
        ("pl-1", "intersects-with", "medium", "Policy and procedures governance supports defining and maintaining responsible-use objectives."),
    ]),
    ("A.9.4", "Operation in line with documented intended use", [
        ("pl-2", "intersects-with", "medium", "Operating an AI system as documented, including its intended use, aligns with maintaining system plans that describe intended operation."),
        ("pl-4", "intersects-with", "medium", "Rules of behavior guide operators, including any required human oversight, to use systems as intended."),
    ]),
    ("A.10.2", "Allocating AI accountability across third parties", [
        ("sa-9", "equivalent-to", "high", "External system services define shared security and governance responsibilities."),
        ("sr-2", "intersects-with", "high", "Supply chain risk management plan allocates third-party risk ownership."),
    ]),
    ("A.10.3", "Due diligence and security controls for AI suppliers", [
        ("sr-6", "equivalent-to", "high", "Supplier assessments evaluate third-party AI model and API providers."),
        ("sa-4", "intersects-with", "high", "Acquisition process embeds AI security/trust terms in vendor contracts."),
    ]),
    ("A.10.4", "Communicating AI obligations and guidance to customers", [
        ("sa-5", "intersects-with", "high", "System documentation informs customers of safe operating requirements."),
        ("pt-5", "intersects-with", "medium", "Notices communicate data handling expectations to customers."),
    ]),
]

# Curated NIST AI RMF 1.0 subcategory -> SP 800-53 Rev 5 mappings (covers all 72 leaf subcategories)
AI_RMF_1_0_CATEGORY_DEFAULTS: dict[str, list[tuple[str, str, str, str]]] = {
    "GOVERN_1": [
        ("pm-1", "intersects-with", "high", "AI legal, regulatory, and policy governance aligns with enterprise security program planning."),
        ("pl-1", "intersects-with", "medium", "Formal policy and procedure governance supports AI risk management policies."),
    ],
    "GOVERN_2": [
        ("pm-2", "intersects-with", "high", "Accountability structures for AI risk parallel senior security leadership roles."),
        ("at-3", "intersects-with", "medium", "Role-based training equips personnel for AI governance duties."),
    ],
    "GOVERN_3": [
        ("pm-9", "intersects-with", "medium", "Risk management strategy incorporates diverse stakeholder perspectives."),
        ("ps-2", "intersects-with", "medium", "Position risk designation supports clear role allocation."),
    ],
    "GOVERN_4": [
        ("pm-9", "intersects-with", "high", "Organizational risk culture and critical-thinking practices align with risk strategy."),
        ("at-2", "intersects-with", "medium", "Workforce awareness reinforces risk-informed practices."),
    ],
    "GOVERN_5": [
        ("pm-15", "intersects-with", "medium", "External stakeholder engagement aligns with security group and community liaison."),
        ("pt-5", "intersects-with", "medium", "External feedback and transparency align with privacy notice practices."),
    ],
    "GOVERN_6": [
        ("sr-1", "intersects-with", "high", "Third-party AI software and data risk policies align with supply chain risk management."),
        ("sa-9", "intersects-with", "high", "External system services govern third-party AI providers."),
    ],
    "MAP_1": [
        ("pl-2", "intersects-with", "high", "Establishing AI system context and intended purpose aligns with system security planning."),
        ("ra-2", "intersects-with", "high", "Categorizing system impact establishes risk context."),
    ],
    "MAP_2": [
        ("ra-2", "intersects-with", "high", "Categorizing AI system capabilities and constraints aligns with security categorization."),
        ("cm-8", "intersects-with", "medium", "System component inventory catalogs AI components and interfaces."),
    ],
    "MAP_3": [
        ("ra-3", "intersects-with", "high", "Identifying AI benefits, costs, and failure modes aligns with risk assessment."),
        ("sa-8", "intersects-with", "medium", "Engineering principles evaluate operational trade-offs."),
    ],
    "MAP_4": [
        ("ra-3", "intersects-with", "high", "Mapping risks across third-party data and models aligns with risk assessment."),
        ("sr-3", "intersects-with", "high", "Supply chain controls identify third-party component risks."),
    ],
    "MAP_5": [
        ("ra-8", "intersects-with", "high", "Characterizing impacts on individuals and groups aligns with privacy impact assessment."),
        ("ra-3", "intersects-with", "high", "Impact severity and likelihood analysis are core to RA-3."),
    ],
    "MEASURE_1": [
        ("ca-7", "intersects-with", "high", "Defining and applying AI risk metrics aligns with continuous monitoring."),
        ("pm-6", "intersects-with", "high", "Measures of performance directly support quantitative risk tracking."),
    ],
    "MEASURE_2": [
        ("sa-11", "intersects-with", "high", "Evaluating AI trustworthiness, security, and robustness aligns with developer testing."),
        ("ca-2", "intersects-with", "high", "Independent control assessments validate trustworthiness claims."),
    ],
    "MEASURE_3": [
        ("si-4", "intersects-with", "high", "Tracking emerging and post-deployment AI risks aligns with system monitoring."),
        ("ra-5", "intersects-with", "medium", "Ongoing vulnerability monitoring detects newly emerging flaws."),
    ],
    "MEASURE_4": [
        ("ca-7", "intersects-with", "medium", "Evaluating measurement effectiveness feeds continuous monitoring improvements."),
        ("pm-6", "intersects-with", "medium", "Reviewing performance measures ensures metrics remain decision-useful."),
    ],
    "MANAGE_1": [
        ("pm-9", "intersects-with", "high", "Prioritizing and allocating resources to AI risks aligns with risk management strategy."),
        ("ra-7", "intersects-with", "high", "Risk response directly operationalizes risk treatment decisions."),
    ],
    "MANAGE_2": [
        ("ra-7", "intersects-with", "high", "Planning and executing risk mitigations aligns with risk response."),
        ("ir-4", "intersects-with", "medium", "Incident handling provides mechanisms to suspend or remediate failing AI systems."),
    ],
    "MANAGE_3": [
        ("sr-6", "intersects-with", "high", "Managing third-party AI entity risks aligns with supplier assessments."),
        ("sa-9", "intersects-with", "high", "External system services govern ongoing third-party risk management."),
    ],
    "MANAGE_4": [
        ("ca-7", "intersects-with", "high", "Post-deployment risk treatment and feedback loops align with continuous monitoring."),
        ("ir-8", "intersects-with", "medium", "Incident response plans govern communication and recovery from AI harms."),
    ],
}

# Subcategory-level overrides where the category default does not fit the subcategory outcome.
# Format: subcategory id -> [(sp800_53_id, relationship, confidence, rationale), ...]
AI_RMF_1_0_SUBCATEGORY_OVERRIDES: dict[str, list[tuple[str, str, str, str]]] = {
    "GOVERN_1.6": [
        ("cm-8", "intersects-with", "high", "Inventorying AI systems aligns with maintaining a system component inventory."),
        ("pm-5", "intersects-with", "medium", "An organization-wide system inventory supports the AI system inventory."),
    ],
    "GOVERN_1.7": [
        ("mp-6", "intersects-with", "medium", "Safe decommissioning includes sanitizing media and data held by retired AI systems."),
        ("sa-22", "intersects-with", "medium", "Managing unsupported components addresses risks when AI systems or components are phased out."),
    ],
    "GOVERN_2.2": [
        ("at-2", "intersects-with", "high", "AI risk management training for personnel aligns with literacy training and awareness."),
        ("at-3", "intersects-with", "high", "Role-based training equips personnel and partners for AI risk duties."),
    ],
    "GOVERN_6.2": [
        ("cp-2", "intersects-with", "medium", "Contingency planning covers fallback processes for failures in third-party AI systems."),
        ("sa-9", "intersects-with", "medium", "External system services govern reliance on third-party AI providers."),
    ],
    "MANAGE_2.4": [
        ("ir-4", "intersects-with", "medium", "Incident handling includes mechanisms to contain or stop systems that behave unexpectedly."),
        ("cp-2", "intersects-with", "low", "Contingency planning defines fallback operation when an AI system is disengaged."),
    ],
    "MEASURE_2.10": [
        ("ra-8", "intersects-with", "high", "Privacy impact assessments examine privacy risks of systems, including AI systems."),
        ("pt-3", "intersects-with", "medium", "Processing purposes constrain how AI systems use personally identifiable information."),
    ],
    "MEASURE_3.3": [
        ("ir-6", "intersects-with", "medium", "Feedback and appeal channels overlap with reporting mechanisms for problems and incidents."),
        ("pm-15", "intersects-with", "low", "External contact channels support feedback from users and impacted communities."),
    ],
}
