CHAPTER 3: ANALYSIS OF THE SYSTEM AND SPECIFICATION OF 
REQUIREMENTS 
3.1 Beginning 
This chapter provides a thorough examination of the current health worker deployment processes within the Ministry of Health and Child Care (MOHCC) and clearly outlines the criteria for the new Integrated National Health Worker Deployment System (NHWDS). It starts by explaining how the information regarding the current system was collected. Then, it looks critically at the current manual processes, using analytical diagrams that show how data and workflow operate together. The chapter then talks about the main problems with the current system, looks at possible solutions, and ends with a full analysis of the requirements. This analysis lists the functional capabilities and non-functional limitations that will shape the design and development of the NHWDS. This will make sure that it directly fixes the problems and gaps that have been found. 

3.2 Data Collection Methodologies 
A multi-method research approach was employed to gather comprehensive and reliable information about the current health worker deployment system. This triangulation strategy ensures data validity and provides a holistic understanding of the operational environment from diverse stakeholder perspectives (Creswell & Plano Clark, 2018).

3.2.1 Semi-Structured Interviews 
Description: In-depth interviews were conducted with key stakeholders including HR managers, deployment officers, and senior administrators at MOHCC headquarters, provincial offices, and district offices. A total of 15 interviews were conducted using a standardized interview guide.

Advantages: 
• Enables deep exploration of complex systems and human experiences (Kvale & Brinkmann, 2009)
• Flexible framework allows probing into unanticipated but relevant themes (Peters, Tran & Adam, 2018)
• Provides rich qualitative data on stakeholder perceptions and experiences
• Allows for clarification and follow-up questions during the interview process

Disadvantages:
• Time-intensive process requiring significant resources for transcription and analysis (Saunders et al., 2019)
• Data quality depends on interviewer expertise and interpersonal skills
• Potential for interviewee bias or reluctance to share sensitive information about inefficiencies
• Limited generalizability due to small sample size

3.2.2 Document Analysis 
Description: Systematic review of existing organizational artifacts including paper-based posting forms, transfer request ledgers, policy circulars, establishment registers, and organizational charts.

Advantages:
• Provides objective, triangulating evidence to validate interview findings (Bowen, 2009)
• Reveals formal policies and procedures that may differ from actual practice
• Offers historical perspective on system evolution and policy changes
• Cost-effective method that doesn't require direct stakeholder participation

Disadvantages:
• Documents may be outdated, incomplete, or not reflective of current practices (Yin, 2018)
• Limited insight into informal processes and human factors
• May not capture "work as done" versus "work as imagined" (Hollnagel, 2017)
• Requires careful interpretation to avoid misrepresentation of organizational reality

3.2.3 Direct Observations 
Description: Structured observations of deployment processes at selected HR offices to document actual workflows, communication channels, and tools used in daily operations.

Advantages:
• Reveals practical bottlenecks and informal solutions not captured in documents (Patton, 2015)
• Provides first-hand understanding of physical file handling challenges
• Captures non-verbal communication and contextual factors
• Validates information obtained through other methods

Disadvantages:
• Observer presence may alter staff behavior (Hawthorne Effect) (Roethlisberger & Dickson, 1939)
• Limited to processes occurring during observation periods
• Potential for observer bias in interpretation of events
• May not capture infrequent but important processes 

1.	Analysis of the Existing System 
The existing health worker deployment system is primarily manual and paper-based. The basis of the system focuses around physical files for each health professional and facility, administered through a decentralized network of HR offices. Communication between national, provincial, and district levels is conducted by formal letters, memoranda, and telephone conversations. While certain digital silos exist (e.g., a standalone HRH register for census data and a separate payroll system), they are not connected with the deployment decision-making process. Vacancy information is compiled manually from district reports, and the matching of staff to posts relies significantly on the knowledge of individual HR professionals, with limited organized monitoring or auditing. 

3.4 Process Analysis 
The existing method for deploying a health professional is linear, sequential, and riddled with delays. The core process can be summarized as follows: 
1.	A vacancy is detected at a health facility and a manual request form is filled by the District Health Executive (DHE). 
2.	This form is forwarded via courier or internal mail to the Provincial Health Executive (PHE) for endorsement. 
3.	The endorsed request is subsequently forwarded to the MOHCC Headquarters HR department. 
4.	HR officers manually assess the availability of acceptable staff from a central registry or list of candidates. 
5.	A posting letter is drafted, authorized by senior management, and then sent back through the province and district offices. 
6.	The health worker finally receives the posting letter, frequently weeks or months after the initial request.

The following activity diagram represents this laborious process: 
text 
[Activity Diagram: Current Manual Deployment Process] 

+----------------+ +---------------------+ +-------------------+ 
| District Level | | Provincial Level | | National Level | 
+----------------+ +---------------------+ +-------------------+ 
| | | 
| Identify Vacancy | | 
|------------------------>| | 
| | | 
| Complete Request Form | | 
|------------------------>| | 
| | | 
| | Endorse Request | 
| |------------------------>| 
| | | 
| | | Manual Staff Matching 
| | |------------------------> 
| | | 
| | | Draft & Approve Posting 
| | |------------------------> 
| | | 
| | Receive Posting Letter | 
| |<------------------------| 
| | | 
| Receive Posting Letter | | 
|<------------------------| | 
| | | 
| Notify Health Worker | | 
|------------------------>| | 
Figure 3.1: Activity Diagram of the Current Manual Deployment System 

                    ┌─────────────────────────────────────┐
                    │                                     │
                    │         District Level              │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ 1. Identify Vacancy
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │         Provincial Level            │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ 2. Complete Request Form
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │         National Level              │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ 3. Endorse Request
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │         HR Department               │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ 4. Manual Staff Matching
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │         Senior Management           │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ 5. Draft & Approve Posting
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │         Health Worker               │
                    │                                     │
                    └─────────────────────────────────────┘

3.5 Data Analysis 
•	In the current system, data flow is fragmented and replicates the poor physical workflow. 
Input: Data is inputted manually at many points via paper forms (vacancy inquiries, application forms, posting letters). This leads to severe data redundancy and a high chance of transcribing errors. 
•	Processing: Data "processing" requires physical sorting of data, manual look-ups in ledgers, and verbal/written communication between officers. There is no automated validation or computation. 
•	Output: The principal outputs are physical documents: posting letters, monthly vacancy reports typed in Word or Excel, and manual entries in establishment registers. These outputs are static and fast become outdated. 

The following diagrams depict the system's boundaries and internal data flow: 
text 
[Context Diagram: Current System] 

+-----------------------+ 
| | 
| MOHCC HR System | 
| (Manual, Paper-Based)| 
| | 
+----------+------------+ 
| 
| Vacancy Reports, Posting Letters 
v 
+----------+------------+ 
| | 
| External Entities | 
| | 
| District Offices <--> | 
| Provincial Offices<-->| 
| Health Workers | 
| Training Institutions | 
| | 
+-----------------------+ 
Figure 3.2: Context Diagram of the Current System 
text 
[Data Flow Diagram (DFD Level 0): Current System] 

+-----------------+ Paper Forms +----------------------+ 
| District Office |------------------>| | 
+-----------------+ | | 
| 1.0 Process | 
+-----------------+ Paper Forms | Deployment Requests | 
| Provincial Office|----------------->| | 
+-----------------+ | | 
+----------+-----------+ 
+-----------------+ Posting Letters | 
| Health Worker |<-----------------------------+ 
+-----------------+ 
Figure 3.3: Data Flow Diagram (Level 0) of the Current System

                    ┌─────────────────────────────────────┐
                    │                                     │
                    │         District Office              │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ Paper Forms
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │        1.0 Process                 │
                    │      Deployment Requests           │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ Posting Letters
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │         Health Worker               │
                    │                                     │
                    └─────────────────────────────────────┘

                    ┌─────────────────────────────────────┐
                    │                                     │
                    │      Provincial Office              │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ Paper Forms
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │        1.0 Process                 │
                    │      Deployment Requests           │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ Approval Decisions
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │         MOHCC Headquarters          │
                    │                                     │
                    └─────────────────────────────────────┘

3.6 Weaknesses of the Current System
The diagnostic study of the existing health worker deployment framework indicates severe systemic deficiencies that critically weaken the efficiency, equity, and accountability of the Ministry's human resource management. These shortcomings are not isolated but rather interrelated, generating a cycle of inefficiency and unfairness. 
1.	Pronounced Operational Delays: The reliance on a sequential, paper-based approval chain including district, province, and national levels inevitably generates major bottlenecks. The actual transit of papers and manual processing at each level results in an extremely long time-to-post, typically reaching several months. This leads to lengthy vacancy periods in health facilities, which immediately interrupts service continuity, increases the pressure on current staff, and ultimately impairs the quality of patient treatment (Chikafu & Mash, 2019). 
2.	Systemic Lack of Transparency and Auditability: The decision-making process for deployments and transfers is opaque, with no standardized mechanism for tracking the rationale behind specific postings. The absence of a clear, immutable audit trail obscures responsibility and encourages an environment open to malpractices, including favoritism, bias, or corruption. This lack of openness erodes faith in the system among health personnel and the public (WHO, 2017). 
3.	Critical Data Fragmentation and Inconsistency: Vital worker data is spread among incompatible silos, including paper personnel files, isolated HRH registrations, and a separate payroll system. This fragmentation inhibits a uniform, real-time perspective of the workforce, leading to obsolete vacancy information, errors in personnel records, and an inability to execute meaningful data analytics. Consequently, this affects evidence-based planning and strategic decision-making at the policy level (World Bank, 2017).
4.	Propagation of Geographic Health Inequities: The existing system lacks an objective, rules-based algorithm for matching health personnel to vacant postings. This absence reinforces and exacerbates the substantial urban-rural maldistribution of the health staff. Without a systematic method to prioritize hard-to-reach and underserved areas based on predetermined criteria (e.g., hardship indices, population need), the system fails to advance the key tenet of health equity (WHO, 2023). 
5.	High and Recurrent Operational Costs: The manual system takes a disproportionate amount of administrative time and financial resources. Costs connected with printing, physical storage, courier services for document transmission, and manual data reconciliation are large and ongoing. This represents a huge inefficiency in public expenditure that may be allocated towards more impactful health treatments (World Bank, 2017). 
6.	Limited Capacity for Strategic Insight and Planning: The inability to dynamically aggregate, analyze, and report on workforce data in real-time substantially affects the MOHCC's strategic functions. Policymakers are unable to adequately monitor important performance indicators—such as attrition rates, transfer trends, and rural coverage—thereby impeding proactive workforce planning, policy evaluation, and responsive management (WHO, 2017).

3.7 Evaluation of Alternatives 
A thorough review of prospective solutions was conducted to find the best realistic path forward for fixing the observed issues. Three key possibilities were evaluated and reviewed against the project's strategic objectives. 

3.7.1 Outsourcing 
The option of entirely outsourcing the creation and management of the NHWDS to a third-party provider was examined but ultimately rejected due to substantial strategic concerns. 

Rationale for Rejection: 
Long-Term Financial Sustainability: Vendor lock-in can lead to expensive long-term expenditures for licensing, adaptations, and continuing maintenance, which are generally unsustainable for public sector budgets. 
•	Data Security and Sovereignty Risks: Handing control of sensitive health worker and payroll data to an external organization creates major concerns over data confidentiality, privacy breaches, and compliance with national data protection regulations. 
•	Inhibited Local Capacity Development: Complete outsourcing skips the potential to acquire important in-house technical skills, establishing a constant dependent on external vendors and compromising the MOHCC's long-term autonomy in system administration and evolution (Scott, George & Harvey, 2020). 

3.7.2 Improvement of the Current System 
The idea of making incremental changes to the existing manual system was also reviewed and deemed as unsatisfactory. 

Rationale for Rejection:
•	Fundamental Limitations of Manual Processes: No amount of improvement to paper forms or file systems will overcome the fundamental inefficiencies of physical workflows, such as sluggish transmission speeds, high error rates, and an inability to give real-time data access. 
•	Lack of Integration and Scalability: An enhanced manual system cannot achieve the necessary integration with digital systems like payroll and HRH registries. It is intrinsically not scalable to satisfy the expanding data and reporting demands of a national health system. 
•	Non-Compliance with Modern Standards: A paper-based system, even an enhanced one, cannot align with the digital reporting requirements of the National Health Workforce Accounts (NHWA) or support the data-driven governance models advocated by global health agencies (WHO, 2017). 

3.7.3 In-House Development of a New System 
The selected alternative is the in-house creation (with possibilities for targeted technical partnership) of a new, integrated digital NHWDS. 


Rationale for Selection: 
•	Strategic Alignment and Ownership: This strategy ensures the system is tailor-made to solve the specific vulnerabilities indicated in Section 3.6 and allows the MOHCC to retain complete strategic ownership, control, and institutional expertise of an important national asset. 
•	Cost-Effectiveness and Sustainability: As outlined in the economic feasibility analysis (Chapter 2), the expected development cost of US$22,000 is reasonable and the long-term operations costs are lower than outsourcing. It is a prudent investment with a high return in operational savings and enhanced health outcomes. 
o Foundation for a Digital Ecosystem: A newly built system can be architected from the ground up for interoperability, using APIs to easily integrate existing siloed systems and to readily interact with future digital health efforts, thereby future-proofing the investment. 

3.8 Requirements Analysis 
The requirements for the NHWDS are deliberately designed to serve as a direct countermeasure to the flaws outlined in Section 3.6. They are classified into functional requirements (what the system will do) and non-functional requirements (how the system will operate). 

3.8.1 Functional Requirements 
These outline the essential behaviors and features that the NHWDS must show to support the business activities of health worker deployment. 
1.	User Management: Secure registration, authentication, and role-based authorization for all system users (Health Workers, HR Officers, Managers, Administrators). 
2.	Master Data Management: Comprehensive modules for maintaining and validating data on health personnel, health facilities, posts, and incentive systems. 
3.	Vacancy and Deployment Lifecycle Management: Functionality for detecting, posting, and managing vacancies; and for initiating, processing, and tracking deployment and transfer requests. 
4.	Rules-Based Matching Engine: An algorithmic engine that automatically matches health workers to vacancies based on customizable rules (qualifications, experience, hardship scores, staffing norms). 
5.	Automated Workflow Orchestration: Digital routing of requests through predetermined approval chains with electronic signatures, alerts, and escalation protocols to reduce human handoffs. 
6.	Reporting and Analytics Dashboard: Dynamic development of NHWA-aligned reports, real-time dashboards on vacancies, distribution equity, time-to-post measures, and other critical performance factors. 
7.	Audit and Accountability Trail: Comprehensive tracking of all user actions and system choices to provide full traceability and transparency. 
8.	Notification Subsystem: Automated notifications and status updates given via email and/or SMS to relevant stakeholders. 

Figure 3.4: Use Case Diagram for the Proposed NHWDS

                    ┌─────────────────────────────────────┐
                    │                                     │
                    │        System Administrator         │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ Manage User Accounts
                                  │ Define Matching Rules
                                  │ System Configuration
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │         HR Manager                  │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ Approve Transfer
                                  │ View Deployment Dashboard
                                  │ Generate Reports
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │      Provincial Director            │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ Review Applications
                                  │ Monitor Performance
                                  │ Regional Reports
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │        District Officer             │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ Submit Vacancy Requests
                                  │ Local Staff Management
                                  │ District Reports
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │         Health Worker               │
                    │                                     │
                    └─────────────┬───────────────────────┘
                                  │
                                  │ Apply for Transfer
                                  │ Track Application Status
                                  │ Update Profile
                                  │ View Career History
                                  │
                    ┌─────────────▼───────────────────────┐
                    │                                     │
                    │           NHWDS System              │
                    │                                     │
                    │ • Manage User Accounts              │
                    │ • Define Matching Rules             │
                    │ • Approve Transfer                  │
                    │ • View Deployment Dashboard         │
                    │ • Apply for Transfer                │
                    │ • Track Application Status          │
                    │ • Generate Reports                  │
                    │ • Review Applications               │
                    │ • Monitor Performance               │
                    │ • Submit Vacancy Requests           │
                    │ • Local Staff Management            │
                    │ • Update Profile                    │
                    │ • View Career History               │
                    │                                     │
                    └─────────────────────────────────────┘ 

3.8.2 Non-Functional Requirements 
These establish the qualitative features and restrictions that govern the system's functioning and evolution. 

Category Requirement Specification 
•	Performance The system shall support up to 1,000 concurrent users with an average response time of <2 seconds for important transactions under normal load. Security Implementation of role-based access control (RBAC), encryption of data in transit (TLS/SSL) and at rest, and compliance with the Zimbabwe Data Protection Act [2021] to ensure confidentiality and integrity. 

•	Reliability & Availability:
 The system shall maintain 99.5% uptime outside of planned maintenance windows, with automated daily backups and a disaster recovery strategy to assure business continuity. 
•	Scalability: 
The architecture shall be modular and scalable to allow a 50% increase in user base and data volume over the next five years without considerable re-engineering. 
Usability The user interface will be intuitive and need minimum training, built for users with diverse levels of computer literacy, and comply with core web accessibility requirements (WCAG 2.1 Level AA). 
•	Interoperability: 
The system shall expose and consume data through RESTful APIs to promote smooth connection with the HRHIS, payroll system, and other national digital health platforms. 
•	Maintainability: 
The source code will be well-documented, adhere to standard coding principles, and have a modular structure to permit easy debugging, updating, and feature addition by in-house or partner developers.

3.8.3 Development Tools and Technologies
The NHWDS will be developed using a comprehensive suite of modern, proven technologies selected for their reliability, scalability, and cost-effectiveness. The following table outlines the specific tools and technologies that will be employed throughout the development lifecycle:

Table 3.1: Development Tools and Technologies for NHWDS

| Category | Tool/Technology | Version | Purpose | Justification |
|----------|----------------|---------|---------|---------------|
| **Backend Framework** | Django | 4.2+ | Web application framework | Mature, secure, built-in admin interface, excellent for rapid development |
| **Programming Language** | Python | 3.11+ | Core development language | Readable syntax, extensive libraries, strong community support |
| **Database** | PostgreSQL | 15+ | Primary data storage | ACID compliance, excellent performance, open-source, robust data integrity |
| **Frontend Framework** | React | 18+ | User interface development | Component-based architecture, excellent state management, responsive design |
| **CSS Framework** | Bootstrap | 5.3+ | UI styling and responsiveness | Mobile-first design, extensive component library, accessibility features |
| **Web Server** | Nginx | 1.24+ | Reverse proxy and static file serving | High performance, low memory footprint, excellent for production |
| **Application Server** | Gunicorn | 21+ | WSGI HTTP server | Production-ready, process management, easy deployment |
| **Version Control** | Git | 2.40+ | Source code management | Industry standard, distributed version control, excellent branching |
| **Repository Hosting** | GitHub | Latest | Code repository and collaboration | Free for public repos, excellent CI/CD integration, collaboration tools |
| **Development Environment** | Docker | 24+ | Containerization | Consistent development environment, easy deployment, scalability |
| **Database Migration** | Django Migrations | Built-in | Database schema management | Automated schema changes, version control for database structure |
| **API Documentation** | Django REST Framework | 3.14+ | RESTful API development | Auto-generated documentation, serialization, authentication |
| **Testing Framework** | pytest | 7.4+ | Unit and integration testing | Simple syntax, excellent fixtures, comprehensive test coverage |
| **Code Quality** | Black | 23+ | Code formatting | Consistent code style, automated formatting |
| **Linting** | flake8 | 6.0+ | Code quality checking | PEP 8 compliance, error detection, maintainable code |
| **Security Scanning** | Bandit | 1.7+ | Security vulnerability detection | Python security best practices, vulnerability identification |
| **Frontend Testing** | Jest | 29+ | JavaScript testing | Fast, comprehensive testing, snapshot testing |
| **UI Testing** | Cypress | 13+ | End-to-end testing | Real browser testing, excellent debugging, reliable automation |
| **Database Management** | pgAdmin | 7+ | Database administration | Web-based interface, query builder, user management |
| **API Testing** | Postman | 10+ | API development and testing | Request building, automated testing, documentation |
| **Monitoring** | Sentry | Latest | Error tracking and monitoring | Real-time error tracking, performance monitoring, alerting |
| **Logging** | Python Logging | Built-in | Application logging | Structured logging, multiple handlers, configurable levels |
| **Deployment** | Docker Compose | 2.20+ | Multi-container orchestration | Easy local development, production deployment, service management |
| **Cloud Platform** | DigitalOcean | Latest | Production hosting | Cost-effective, reliable, good performance, easy scaling |
| **SSL/TLS** | Let's Encrypt | Latest | SSL certificate management | Free SSL certificates, automated renewal, security |
| **Backup** | pg_dump | Built-in | Database backup | Automated backups, point-in-time recovery, data protection |
| **Documentation** | Sphinx | 7.1+ | Technical documentation | Auto-generated docs, multiple output formats, version control |
| **Project Management** | GitHub Projects | Latest | Task and issue tracking | Integrated with code repository, agile methodology support |
| **Design** | Figma | Latest | UI/UX design | Collaborative design, prototyping, design system management |
| **Performance Testing** | Locust | 2.17+ | Load testing | Python-based, distributed testing, real-time monitoring |
| **Code Coverage** | Coverage.py | 7.3+ | Test coverage analysis | Comprehensive coverage reporting, HTML reports, CI integration |

**Technology Stack Rationale:**
The selected technology stack prioritizes open-source solutions to minimize licensing costs while ensuring enterprise-grade reliability and security. The Django framework provides rapid development capabilities with built-in security features, while PostgreSQL offers robust data integrity essential for sensitive health workforce data. The React frontend ensures a modern, responsive user experience across all devices, and the containerized deployment approach using Docker ensures consistent environments from development to production.

**Development Methodology:**
The project will follow Agile development principles with two-week sprints, continuous integration/continuous deployment (CI/CD) pipelines, and comprehensive testing at all levels. This approach ensures rapid iteration, early bug detection, and high-quality deliverables that meet the specified functional and non-functional requirements. 

3.9 Conclusion 
This chapter has offered a systematic and evidence-based study of the existing health worker deployment system, convincingly pinpointing its fundamental shortcomings in terms of efficiency, transparency, and equity. Through comprehensive information collecting, process mapping, and data flow analysis, the flaws of the manual, paper-based paradigm were conclusively established. The ensuing review of alternatives logically justified the selection of in-house development for a new, integrated digital NHWDS as the sole realistic road to revolutionary improvement. The extensive requirements analysis offered herein encompassing both exact functional capabilities and robust non-functional standards serves as a definitive template. This blueprint clearly connects the system's features to the correction of the identified shortcomings, guaranteeing the next system design, outlined in the next chapter, would be purpose-built to build a more efficient, transparent, and equitable health workforce for Zimbabwe.


References
Bowen, G. A. (2009) 'Document analysis as a qualitative research method', Qualitative Research Journal, 9(2), pp. 27-40.
Chikafu, R. & Mash, R. (2019) 'Rural health worker shortages and service delivery challenges in Zimbabwe', African Journal of Primary Health Care & Family Medicine, 11(1), pp. 1–8.
Creswell, J. W. & Plano Clark, V. L. (2018) Designing and conducting mixed methods research. 3rd edn. Los Angeles: SAGE Publications.
Hollnagel, E. (2017) 'Safety-II in practice: Developing the resilience potentials'. London: Routledge.
Kvale, S. & Brinkmann, S. (2009) 'InterViews: Learning the craft of qualitative research interviewing'. 2nd edn. Los Angeles: SAGE Publications.
Patton, M. Q. (2015) 'Qualitative research and evaluation methods'. 4th edn. Thousand Oaks: SAGE Publications.
Peters, D. H., Tran, N. T. & Adam, T. (2018) Implementation research in health: A practical guide. Geneva: World Health Organization.
Roethlisberger, F. J. & Dickson, W. J. (1939) 'Management and the worker'. Cambridge: Harvard University Press.
Saunders, M., Lewis, P. & Thornhill, A. (2019) 'Research methods for business students'. 8th edn. Harlow: Pearson Education.
Scott, K., George, A. & Harvey, S. (2020) 'Digital solutions for health worker management in low-resource settings', Journal of Health Informatics in Developing Countries, 14(2), pp. 45–60.
World Bank (2017) Global Health Workforce Labor Market Projections to 2030. Washington, DC: World Bank.
World Health Organization (WHO). (2016) Global Strategy on Human Resources for Health: Workforce 2030. Geneva: WHO.
World Health Organization (WHO). (2017) National Health Workforce Accounts: A Handbook. Geneva: WHO.
World Health Organization (WHO). (2023) WHO Guideline on Health Workforce Development, Attraction, Recruitment and Retention in Rural and Remote Areas. Geneva: WHO.
Yin, R. K. (2018) 'Case study research and applications: Design and methods'. 6th edn. Los Angeles: SAGE Publications.

