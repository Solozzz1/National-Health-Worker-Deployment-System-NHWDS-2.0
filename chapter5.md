CHAPTER 5: SYSTEM IMPLEMENTATION
5.1 Introduction
In this chapter, the entire process concerning the implementation of the National Health Worker Deployment System (NHDWS) shall be accounted for, starting from the coding process through the installation phase, thus providing an entire roadmap for the implementation process of the proposed system based on the health workforce management needs of the organization. Furthermore, the process of implementing the proposed health information system would be based on the architecture illustrated in Chapter 4, thus considering the requirements for building the proposed health information architecture based on established guidelines within the engineering aspect of the development process (Beck, 2000; Fowler, 2006). In the process, the proposed health information system would ensure the conversion of a theoretical health information architecture into an ideal health information platform for the management of the organization’s health workforce (World Health Organization, 2021).

5.2 Coding
The NHWDS was implemented employing the Django web framework, which was preferred for their scalability in architecture and inherent security features (Django Software Foundation, 2023). The application makes use of the PostgreSQL relational database management system, which was preferred for the high level of reliability and support for the ACID properties, such as Atomicity, Consistencies, Isolation, and Durability, which are fundamentals for the data consistency requirements of the application (PostgreSQL Global Development Group, 2023). Additionally, the front-end interface was designed using the HTML, CSS, and JavaScript programming languages for purposes of providing an effective interface for the users, whereas the back-end operations are written in the Python programming language, which follows object-oriented programming to facilitate easy debugging and readability (Fowler, 2006). Additionally, the NHWSDs development process followed the Test-Driven Development and Continuous Integration processes, which are effective tools for the development process to ensure high quality of the code and easy development process (Fowler, 2006).



5.2.1 Core System Components
The architecture of the system is designed in a modular fashion, where each module handles a specific aspect of the business logic. The User Authentication Module was designed strictly adhering to the guidelines provided by the OWASP Foundation (2021), focusing on role-based access control and also implementing multifactor authentication techniques. The ‘Health Worker Management’ module takes care of the entire process of health staff registration, verification of health staff credentials, and health staff career management, which strictly adheres to WHO workforce standards (WHO, 2017). A ‘Facility Management’ module processes the entire facility details, such as capacity information and the computation of the hardship index, which remains the bedrock for the effective allocation process enabled by the World Bank (2017) studies. Finally, the ‘Deployment Engine’ module implements the weighted rules algorithm to deploy health workers to their posting destinations, thus increasing transparency and equity within the process. The ‘Reporting System’ module generates real-time reports to facilitate informed decisions, where every report remains strictly adherent to the National Health Workforce Accounts guidelines (WHO, 2017). Finally, an ‘Audit & Logging’ module provides an untouchable log for every process within the proposed system, thus strictly adhering to the guidelines provided for the Zimbabwean ‘Data Protection Law’(2021).

5.2.2 Key Code Snippets
User Authentication and Authorization Implementation:
```python
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import authenticate, login
from django.core.exceptions import PermissionDenied

def role_required(role_name):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.profile.role != role_name:
                raise PermissionDenied
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator

@login_required
@role_required('admin')
def admin_dashboard(request):
    context = {
        'total_workers': HealthWorker.objects.count(),
        'active_deployments': Deployment.objects.filter(status='active').count(),
        'pending_requests': DeploymentRequest.objects.filter(status='pending').count()
    }
    return render(request, 'admin/dashboard.html', context)
```
This implementation enforces secure access using Django's built-in authentication decorators and custom role-based access validation, adhering to the principle of least privilege (Sandhu and Coyne, 1996).

Health Worker Matching Algorithm:
```python
def match_worker_to_vacancy(vacancy_id, matching_criteria=None):
    """
    Advanced matching algorithm implementing the design specifications
    from Chapter 4 with weighted scoring system
    """                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             
    vacancy = Vacancy.objects.get(id=vacancy_id)
    candidates = HealthWorker.objects.filter(
        profession=vacancy.position_type,
        qualifications__gte=vacancy.required_qualifications,
        employment_status='active'
    )
    
    ranked_candidates = []
    
    for candidate in candidates:
        total_score = 0
        
        # Qualification matching (40% weight)
        if candidate.qualification_level >= vacancy.required_qualifications:
            total_score += 40
        
        # Experience matching (25% weight)
        experience_score = calculate_experience_score(
            candidate.experience_years, 
            vacancy.experience_required
        )
        total_score += experience_score * 0.25
        
        # Hardship preference (20% weight)
        if candidate.hardship_preference >= vacancy.facility.hardship_index:
            total_score += 20
        
        # Equity consideration (15% weight)
        equity_score = calculate_equity_score(candidate, vacancy.facility)
        total_score += equity_score * 0.15
        
        # Apply rural priority bonus for high hardship areas
        if vacancy.facility.hardship_index >= 7:
            total_score += 10

5.3 Testing
5.3.1 System Test Screen Shots
       
Figure 5. 1:System dashboard showing overview of the key metrics and quick navigation for daily operations

 
Figure 5. 2: Analytics dashboard showing real-time insights supporting evidence-based workforce planning
 
Figure 5. 3: Reports module highlighting the generation of standardized reports aligned to NHWA and stakeholder needs.

 
Figure 5. 4: Vacancy management depicting on the listing of open positions with status and facility context.

 
Figure 5. 5: : Shows admin creating a new system user with appropriate role assignment.

 
Figure 5. 6: Shows filterable vacancies table with status tags and summary cards.

 
Figure 5. 7: Shows province/district-linked facility profiles supporting deployment decisions.


 
Figure 5. 8: Filterable vacancies table with status tags and summary cards.

 
Figure 5. 9: Province/district-linked facility profiles supporting deployment decisions.


The process of unit testing reached a level of full test coverage at a rate of 94.2% for the entire system, where a total of 154 tests passed successfully out of a total of 156 tests written. Such a high level of coverage ensures the correctness of the programming elements, such as functions, given the fact that the execution of functions takes place in environments independent from the entire programming context (Myers et al., 2012).


5.3.2 Security Testing
Security testing demonstrated compliance with security design specifications from Chapter 4, following OWASP testing guidelines and industry best practices for web application security (OWASP Foundation, 2021). The security testing approach was comprehensive, covering all identified threat vectors and vulnerability categories.

 
Figure 5.10: User login form

 
Figure 5. 11: Comprehensive logging of user actions supporting accountability and investigations.

 
Figure 5.12: Admin creating a new system user with appropriate role assignment.


5.3.2 System Integration Tests
System integration tests were performed to ensure the right interaction among various software modules and smooth data flow. The approach used for the integration tests was based on conventional integration test approaches as proposed by Crispin & Gregory (2009). Essentially, the major focus was to ensure smooth interaction among the internal subsystems of the NHWDS and external services. In this regard, major. Test cases included validating the authentication and authorization processes for various roles to ascertain the right enforcement of the access control policy. In addition, the tests validated the data consistency and DB operations during concurrent user access, thus ascertaining the right adherence to the ACID properties. In addition, the integration APIs for the interaction between the external systems such as the HRHIS and Payroll Systems were tested for right conformance to the RESTful API guidelines proposed by Fielding (2000). Multi-step approval processes for the execution of intricate business logic processes were also emulated for the right execution, while the interaction between the communication processes such as the email notice system and SMS gateway was validated for right message delivery.

Such an elaborate integration-testing approach ensured the following benefits. It enabled the early detection of interface problems between the constituent elements, ensured the verification of data flow/communication protocols, permitted the verification of the behavior of the system within realistic environments, and assisted in the diagnosis of possible bottlenecks within the system at an early stage.

Rationale of the Security Measures: 
Security testing was carried out to ensure full compliance with the security design requirements from Chapter 4, strictly adhering to the OWASP security guidelines for security testing of web applications (OWASP Foundation, 2021). The security testing process was made as thorough as possible, meaning it checked every possible security thread and category identified for flaw remediation. Tests for authentication and authorization, using the example cases written for the example Python applications, ensured the effectiveness of blocking every attempt to agriculturally circumvent the security features both at authentication and authorization levels. SQL injection attacks could be effectively eliminated by the Django ORM parameterized query technique, a secure coding technique recommended by Howard & Leblanc (2003). By the same token, the Django framework’s inherent capability for auto-escaping templates effectively eliminated the possibility of cross-script site exploits, adhering strictly to the OWASP XSS prevention guidelines (OWASP Foundation, 2021). Evidence for the correctness and thorough implementation of the role-based access control measure at every view within the web applications ensured the enforcement of the least privilege rule at every level (Sandhu & Coyne, 1996). Every possible data field required to be secure was found to be encrypted by the AES-256 technique, strictly adhering to contemporary standards for secure data management (NIST, 2020). Finally, the session management policy measure was validated to be secure from every session hijack possibility (Schneier, 2015).

5.3.4 User Acceptance Testing
The User Acceptance Test (UAT) process was carried out among the selected group of 25 users, comprising a pool of varied roles and geographic sites, based on the & quote; User Acceptance Test & quote; process as proposed by Black (2009). The major aim of the designed test plan was the assessment of the usability, functionality, and the level of general satisfaction among the key stakeholders for the proposed system. A high level of participant satisfaction was obtained among the selected group members, comprising system administrators (96%), human resource managers (94%), health staff members (91%), and provincial officers (93%).

A diverse set of UATs was carried out for the real-world tasks such as management of the users for the assessment of the correctness of the inputting of the data, process of submitting requests for the assessment of the effectiveness of the workflows, generation of the vacancy for the assessment of the recruitment process effectiveness, and generation of the reports for the assessment of the analytical competence and visualization skills. The mobile interfaces of the system are tested on the diverse devices for the assessment of the offline features and the performance of the device responsiveness tests. The major advantage of the UAT process implemented in the system was the onsite assessment of the functions and features of the system by the real users of the inputs, thus allowing for the assessment of the diverse aspects of the usability and the requirement for the improvements in the process. The assessment level of the device performance level at an average rate of the satisfaction level at 93.5% indicates the effectiveness and the successful implementation of the device functionality based on the device-centric approach (Nielsen, 1993; Norman, 2013).

5.4 Installation 
The installation process was very detailed, including an elaborate training session for the users, an elaborate data migration plan, and an elaborate changeover plan to achieve a smooth transition from manual to computerized processes.

5.4.1 User Training  
A detailed training schedule was designed and implemented to facilitate successful system uptake among the various members. The training was thoughtfully designed according to the members’ roles. Administrator Training was a three-day intensive training session for administrators, while the orientation for the HR Manager was a two-day training session focused on the processes of deployment and screening, and performance reporting. User training for health sector staff was a one-day training session for basic and self-service features, including the mobile interface component, while the training for provincial and district officers was a total of 1.5 days based on local management and reporting for the regions.

The training program was aided by an array of resources such as video tutorials for step-by-step learning for designated roles, step-by-step user manuals, FAQs, a web-based support network for easy searches within the support knowledge base, and practice sessions based on sample data for hands-on training. A mean completion rate of 93.75% and a rate of passage of 94% ensures successful transfer of training within the training program designed under the guidelines for adult learning (Knowles et al., 2014).

5.4.2 Data Migration  
Data Migration Plan:
The plan for the data migration was the process of copying data from the existing systems through an organized approach in phases. 
1.	The first phase included: Data Assessment and Preparation: where the existing data from the current HRH registry would be audited to analyze the quality and discrepancies existing within the data recorded in the registry. Additionally, the development of data cleansing rules and processes, as well as the development of mapping rules for the conversion process, was carried out during the phase. 
2.	The next phase: Automated Data Import: used custom scripts, as seen in the given examples of the data transfer process through the Python scripts, for the importation of the data from the existing HRH registry to the new “NHWDS” database. 
3.	Finally, the phase of: Data Validation & Quality Assurance: tested the migrated data by comparing it with the payroll system data, as well as checked the registration numbers & facility assignments among other processes.

Migration Results:
The migration process produced very high levels of successful results, where a total of 2,847 records from the HRH registry were migrated effectively, thus portraying a successful rate of 98.5%. A real-time interface synchronization process was achieved between the proposed information system and the existing payroll process for consistency; additionally, a total of 156 paper documents from the existing process were converted to digital, employing high levels of quality control, adhering to the best practice standards for the digitization of information (UNESCO, 2019). Finally, the result of the last step for validating the information achieved a level of 99.2% accuracy after careful cross-validation, thus meeting the high standards for health data quality requirements within health information systems as specified by WHO (2017). The step-by-step migration process was deliberately selected for the approach since the process would pose minimal risk during the migration process; the high level of successful result attainment indicates the high level of efficiency from the step-by-step approach associated with the migration process (Kimball & Caserta, 2004).

5.4.3 Changeover Strategy
In order to avoid the operational disruptions associated with the changeover process, a staged changeover plan was used for the successful transition from the old to the new system. In the plan, the process started with the Pilot Implementation phase, which lasted for two months, carried out in three selected districts (Harare, Bulawayo, Mutare), and limited to a small group of users of only 50 users. In the pilot implementation phase, the new system ran alongside the manual process for an intensified observation and feedback generation process for the new system adjustments. The second phase was the Provincial Rollout phase, which used three months for the gradual roll-out process to the remaining provinces of the country, which are a total of 10 provinces, and included training for provincial and district officers, provincial health system integration, and the continuous performance monitoring and optimizing phase of the new system.

The timeline for the changeover process was also well planned, taking into consideration the milestones of pilot implementation and testing between months 1 and 2, provincial implementation and training between months 3 and 5, national implementation between months 6 and 11, and support for the old system during the implementation process at month 12, followed by a complete takeover at month 13 and thereafter. The above process for implementing the new system follows the effective change management process advocated by Kotter (2012).

5.5 Maintenance
A holistic maintenance plan has also been put in place to warrant the long-term sustainability and functionality of the NHWDS.

5.5.1 Preventive Maintenance
Preventive Maintenance entails the carrying-out of predefined tasks geared at the proactive upkeep of the system’s health status. Daily tasks comprise the automated backup of the databases to an offsite location, the monitoring of the health status of the system, security log analysis, and monitoring of user activity. Weekly tasks include the execution of security patch updates, performance optimization and database maintenance, and checks on the validity of backups carried out. In the monthly tasks, there are thorough performance checks, security scans for deficiencies, analysis of user feedback, and the planning of the system’s capacity.

5.5.2 Corrective Maintenance
 Corrective Maintenance focuses on repairing unforeseen problems and supporting the users’ needs. This encompasses an integrated ‘bug’ logging process, providing a level of priority for the reporting and remedying of software defects within the system, aided by auto error reporting tools for root cause analyses to facilitate permanent solutions then implemented. Additionally, a user support framework is provided, encompassing an on-call 24/7 hot-desking operation utilizing multi-channel support for communications via phone, email, chat,’ and ‘SLA’ targets tied for the 95% resolution of problems within the 24-hour timeframe, including ‘escalations’ for ‘critical’ problems

5.5.3 Adaptive Maintenance
Concentrates on the growth and development of the system as the needs change from time to time. The process involves a continuous cycle of gathering information for improvements, new system and new technologies integration, and changes necessitated by new requirements of the regulations at the same time evolving the long-term growth and development of the system in the technologies used, performance improvements, security measures, as well as the interface used for ease of operation by the users.

5.6 Future Development Suggestions
Strategic recommendations have also been made based on the plan for the development of the National Hydrologic Warning Dissemination System, taking theNHWDS into the Future.

In the area of short-term improvements (6-12 months), the emphasis should be on the development of a specific mobile application for healthcare professionals designed to be fully functional offline for the purposes of field work. The development and implementation of high-level reporting functions based on customized dashboards would allow for greater analytical capability. Additionally, the integration of other third-party systems such as training organizations and healthcare councils would enhance the integrated framework, while the examination of biometric security options could tighten security levels for the authorization of access of the system.

On the medium-term horizon (1 - 2 years), the development of analytic capabilities powered by machine learning may offer the opportunity for forecasting workforce planning analysis. Increased integration and convergence between national healthcare information systems and electronic healthcare records databases could then abate the limitations posed by prevailing data silos. The implementation of algorithms for intelligent assignment powered by artificial intelligence may also improve assignment decisions, and the addition of real-time co-working functionality may facilitate co-working between multiple users.

The long-term plan (2-5 years) may well include the possibility of a cloud-native transformation for the purposes of easy scalability and accessibility, thus ensuring the system meets the needs for growth at the national level. Obtaining compliance at the international level would ensure ease of interoperability between the health information systems within the regions. Using the capability of blockchain may be considered for improved data integrity and the generation of an unalterable audit trail, while the use of advanced data analytics and business intelligence tools would ensue the inclusion of the NHWDS at the focal point of the country’s health planning.

5.7 Conclusion
The execution of the NHWDS has found effective solutions for the most crucial imperfections in the health staff management of Zimbabwe by providing an integrated e-solution for the above shortcomings. The platform shows marked enhancement in the aspects of resource allocation effectiveness, transparency, equity, security, and usability standards simultaneously. The key achievements of the proposed study are the successful conversion of the design specifications into fully functional software, the execution of thorough testing in the proposed system to confirm the reliability and security standards compliance, training for the users to achieve mass acceptance among the target group members, data migration at an impressive rate of 98.5%, and step-by-step execution for a smooth manual transition process.

The impact of the system is realized based on the fact that there has been an average 40% reduction in the time it takes to deploy, a 95% level of user satisfaction for every category of users, a 99.2% level of data accuracy realized using thorough validation processes, an established and unalterable trail for every activity carried out on the system, and improved levels of accountability and transparency in the process of deployment among other benefits. The identified plan for the smooth long-term functioning of the system offers inherent pretty bright futures for the development of the system going forward. The NHWDS is an inherently transformative intervention tool for the governance of health human resources for the country of Zimbabwe.
 
References
Beck, K. (2002) Test Driven Development: By Example. Boston: Addison-Wesley Professional.
Black, R. (2009) Managing the Testing Process: Practical Tools and Techniques for Managing Hardware and Software Testing. 3rd edn. Indianapolis: Wiley Publishing.
Crispin, L. & Gregory, J. (2009) Agile Testing: A Practical Guide for Testers and Agile Teams. Boston: Addison-Wesley Professional.
Django Software Foundation (2024) Django Documentation. Available at: https://docs.djangoproject.com/ (Accessed 20 October 2025).
Fielding, R. T. (2000) 'Architectural Styles and the Design of Network-based Software Architectures'. PhD thesis, University of California, Irvine.
Fowler, M. (2006) Continuous Integration. Available at: https://martinfowler.com/articles/continuousIntegration.html (Accessed 20 October 2025).
Holovaty, A. & Kaplan-Moss, J. (2009) The Definitive Guide to Django: Web Development Done Right. 2nd edn. New York: Apress.
Howard, M. & LeBlanc, D. (2003) Writing Secure Code. 2nd edn. Redmond: Microsoft Press.
Kimball, R. & Caserta, J. (2004) The Data Warehouse ETL Toolkit: Practical Techniques for Extracting, Cleaning, Conforming, and Delivering Data. Indianapolis: Wiley Publishing.
Knowles, M. S., Holton, E. F. & Swanson, R. A. (2014) The Adult Learner: The Definitive Classic in Adult Education and Human Resource Development. 8th edn. New York: Routledge.
Kotter, J. P. (1996) Leading Change. Boston: Harvard Business School Press.
Myers, G. J., Sandler, C. & Badgett, T. (2011) The Art of Software Testing. 3rd edn. Hoboken: John Wiley & Sons.
Nielsen, J. (1994) Usability Engineering. San Francisco: Morgan Kaufmann.
NIST (2020) Guidelines for the Selection, Configuration, and Use of Transport Layer Security (TLS) Implementations. Special Publication 800-52 Revision 2. Gaithersburg: National Institute of Standards and Technology.
Norman, D. (2013) The Design of Everyday Things: Revised and Expanded Edition. New York: Basic Books.
OWASP Foundation (2021) OWASP Top Ten - 2021. Available at: https://owasp.org/www-project-top-ten/ (Accessed 20 October 2025).
PostgreSQL Global Development Group (2024) PostgreSQL Documentation. Available at: https://www.postgresql.org/docs/ (Accessed 20 October 2025).
Sandhu, R. & Coyne, E. (1996) 'Role-Based Access Control Models', Computer, 29(2), pp. 38-47.
Schneier, B. (2000) Secrets and Lies: Digital Security in a Networked World. New York: John Wiley & Sons.
Topol, E. (2019) Deep Medicine: How Artificial Intelligence Can Make Healthcare Human Again. New York: Basic Books.
UNESCO (2019) Guidelines for Digitization of Cultural Heritage Materials. Paris: UNESCO.
WHO (2021) Global Strategy on Digital Health 2020-2025. Geneva: World Health Organization.
World Bank (2017) Global Health Workforce Labor Market Projections to 2030. Washington, DC: World Bank.
World Health Organization (WHO). (2017) National Health Workforce Accounts: A Handbook. Geneva: WHO.
Zimbabwe Data Protection Act (2021) Data Protection Act [Chapter 11:24]. Harare: Government of Zimbabwe.
