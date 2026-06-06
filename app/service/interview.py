import google.generativeai as genai
import re
from typing import List

from app.config import GEMINI_API_KEY
from app.schemas.interview import InterviewCategory, QuestionAnswer

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-1.5-flash")


class InterviewService:
    
    ROLE_SPECIFIC_QUESTIONS = {
        "java": {
            "technical": [
                ("What is the difference between JDK, JRE, and JVM?", "JDK (Java Development Kit) includes tools for development, JRE (Java Runtime Environment) is needed to run Java programs, and JVM (Java Virtual Machine) executes Java bytecode."),
                ("Explain the concept of inheritance in Java.", "Inheritance allows a class to acquire properties and methods from another class. It's used to establish relationships and promote code reusability using the 'extends' keyword."),
                ("What is the difference between ArrayList and LinkedList?", "ArrayList uses dynamic arrays for storage with fast access (O(1)) but slow insertion/deletion (O(n)). LinkedList uses doubly linked lists with slower access but faster insertion/deletion."),
                ("Explain the concept of polymorphism in Java.", "Polymorphism allows objects to take multiple forms. Method overriding (runtime) and method overloading (compile-time) are two types of polymorphism."),
                ("What are access modifiers in Java?", "Access modifiers control visibility: public (everywhere), protected (same package and subclasses), private (only in the class), and default (same package)."),
            ],
            "hr": [
                ("Why are you interested in this Java position with {experience} years of experience?", "I'm passionate about building robust, scalable applications with Java and excited to contribute to your team's success."),
                ("Describe a challenging project you worked on.", "I developed a microservices-based system where I had to handle distributed transactions and performance optimization, which enhanced my problem-solving skills."),
                ("How do you handle disagreements with team members?", "I believe in open communication, understanding different perspectives, and finding collaborative solutions through discussion."),
            ]
        },
        "python": {
            "technical": [
                ("What are the key differences between lists and tuples?", "Lists are mutable (can be modified), while tuples are immutable. Lists use square brackets [], tuples use parentheses (). Tuples are faster and more memory efficient."),
                ("Explain the concept of decorators in Python.", "Decorators are functions that modify the behavior of another function or class without permanently changing it. They use the @ symbol and are commonly used for logging, authentication, and validation."),
                ("What is the difference between == and 'is' operators?", "== checks for value equality, while 'is' checks for object identity. For example, [1,2] == [1,2] is True but [1,2] is [1,2] is False."),
                ("Explain list comprehension with an example.", "List comprehension is a concise way to create lists. Example: [x*2 for x in range(5)] creates [0, 2, 4, 6, 8]."),
                ("What is a lambda function?", "Lambda is an anonymous function using the syntax lambda arguments: expression. Example: square = lambda x: x**2"),
            ],
            "hr": [
                ("Why are you interested in this Python position with {experience} years of experience?", "I'm passionate about Python development and excited about the opportunity to build impactful applications with your team."),
                ("Describe a challenging project you worked on.", "I built an automated data pipeline that processed millions of records, which taught me valuable optimization and debugging skills."),
                ("How do you handle disagreements with team members?", "I believe in open communication, listening to different perspectives, and finding collaborative solutions."),
            ]
        },
        "javascript": {
            "technical": [
                ("What is the difference between var, let, and const?", "var is function-scoped and can be redeclared. let is block-scoped and cannot be redeclared. const is block-scoped and cannot be reassigned after initialization."),
                ("Explain closures in JavaScript.", "A closure is a function that has access to variables from its outer scope even after the outer function returns. They're useful for data privacy and callback functions."),
                ("What is the difference between == and ===?", "== performs type coercion before comparison (loose equality), while === compares both value and type without coercion (strict equality)."),
                ("Explain async/await in JavaScript.", "async/await is a syntax for handling asynchronous operations. async functions return a Promise, and await pauses execution until the Promise resolves."),
                ("What are arrow functions and how do they differ from regular functions?", "Arrow functions have shorter syntax and lexically bind 'this'. They cannot be used as constructors and don't have their own 'arguments' object."),
            ],
            "hr": [
                ("Why are you interested in this JavaScript position with {experience} years of experience?", "I'm passionate about building interactive web applications and excited to contribute to your team with my JavaScript expertise."),
                ("Describe a challenging project you worked on.", "I developed a real-time collaborative web application with WebSockets, which taught me about event-driven architecture and performance optimization."),
                ("How do you handle disagreements with team members?", "I value open communication and believe in discussing different approaches to find the best solution together."),
            ]
        },
        "react": {
            "technical": [
                ("What is the difference between functional and class components in React?", "Functional components are JavaScript functions that return JSX, while class components extend React.Component. Functional components with hooks now provide the same functionality as class components."),
                ("Explain the concept of React hooks.", "Hooks are functions that let you use state and other React features in functional components. Common hooks include useState, useEffect, useContext, and useReducer."),
                ("What is the virtual DOM in React?", "The virtual DOM is an in-memory representation of the actual DOM. React uses it to optimize rendering by comparing changes (reconciliation) and only updating the necessary parts."),
                ("Explain the difference between state and props.", "Props are read-only data passed from parent to child components. State is mutable data managed within a component that can be updated."),
                ("What is the purpose of useEffect hook?", "useEffect performs side effects in functional components. It runs after render and can be used for data fetching, subscriptions, and DOM updates."),
            ],
            "hr": [
                ("Why are you interested in this React position with {experience} years of experience?", "I'm passionate about building modern, interactive user interfaces with React and excited to contribute to your team's frontend development."),
                ("Describe a challenging project you worked on.", "I built a complex dashboard application with real-time data updates using React hooks and Redux, improving performance and user experience significantly."),
                ("How do you handle disagreements with team members?", "I believe in discussing different technical approaches, considering the pros and cons, and reaching consensus through collaborative problem-solving."),
            ]
        },
        "devops": {
            "technical": [
                ("What is Infrastructure as Code (IaC)?", "IaC is the practice of managing and provisioning computing infrastructure through code and automation tools instead of manual processes."),
                ("Explain the difference between containers and virtual machines.", "Containers virtualize the OS and share the kernel, making them lightweight and fast. VMs virtualize the entire hardware, making them more isolated but heavier."),
                ("What is CI/CD?", "CI/CD stands for Continuous Integration and Continuous Deployment. CI automates testing and integration, while CD automates deployment to production."),
                ("Explain Kubernetes and its main features.", "Kubernetes is a container orchestration platform that automates deployment, scaling, and management of containerized applications across clusters."),
                ("What are the benefits of using Docker?", "Docker provides consistency across environments, isolation, scalability, and efficient resource utilization through containerization."),
            ],
            "hr": [
                ("Why are you interested in this DevOps position with {experience} years of experience?", "I'm passionate about automation, infrastructure reliability, and building scalable systems. I'm excited to contribute to your team's DevOps initiatives."),
                ("Describe a challenging project you worked on.", "I designed and implemented a complete CI/CD pipeline that reduced deployment time from hours to minutes and improved system reliability significantly."),
                ("How do you handle disagreements with team members?", "I approach technical disagreements with data-driven discussions and believe in finding solutions that balance reliability, performance, and team efficiency."),
            ]
        },
        "data scientist": {
            "technical": [
                ("What is the difference between supervised and unsupervised learning?", "Supervised learning uses labeled data to train models and make predictions. Unsupervised learning finds patterns in unlabeled data without predefined outcomes."),
                ("Explain what overfitting and underfitting mean.", "Overfitting occurs when a model learns training data too well, including noise, performing poorly on new data. Underfitting is when a model is too simple to capture data patterns."),
                ("What is feature engineering and why is it important?", "Feature engineering is the process of selecting, transforming, and creating relevant features from raw data. It significantly impacts model performance and accuracy."),
                ("Explain the bias-variance tradeoff.", "Bias refers to errors from overly simplistic models. Variance refers to errors from model sensitivity to training data variations. Balancing them is key to good model performance."),
                ("What evaluation metrics would you use for classification models?", "Common metrics include accuracy, precision, recall, F1-score, ROC-AUC curve, and confusion matrix, chosen based on the specific problem and data distribution."),
            ],
            "hr": [
                ("Why are you interested in this Data Scientist position with {experience} years of experience?", "I'm passionate about deriving insights from data and building predictive models that solve real-world business problems. I'm excited to contribute to data-driven decision making."),
                ("Describe a challenging project you worked on.", "I built a customer churn prediction model that identified at-risk customers with 85% accuracy, leading to significant revenue retention improvements for the company."),
                ("How do you stay updated with machine learning trends?", "I regularly follow research papers, participate in Kaggle competitions, and take online courses to stay current with the latest algorithms and techniques."),
            ]
        },
        "machine learning engineer": {
            "technical": [
                ("What is the difference between machine learning and deep learning?", "Machine learning uses algorithms to learn from data. Deep learning is a subset using neural networks with multiple layers to learn complex patterns."),
                ("Explain how neural networks work.", "Neural networks consist of interconnected nodes (neurons) organized in layers. They learn by adjusting weights during backpropagation to minimize prediction errors."),
                ("What is the purpose of activation functions in neural networks?", "Activation functions introduce non-linearity to neural networks, allowing them to learn complex relationships. Common ones include ReLU, sigmoid, and tanh."),
                ("What is transfer learning and when should it be used?", "Transfer learning uses pre-trained models from one task for another task. It's useful when you have limited data or want to leverage existing knowledge."),
                ("How would you handle imbalanced datasets?", "Techniques include resampling (oversampling/undersampling), using class weights, SMOTE, or choosing appropriate metrics like F1-score and ROC-AUC instead of accuracy."),
            ],
            "hr": [
                ("Why are you interested in this ML Engineer position with {experience} years of experience?", "I'm passionate about developing intelligent systems that can learn and improve from data. I'm excited to work on cutting-edge machine learning projects."),
                ("Describe a challenging project you worked on.", "I developed a recommendation system using collaborative filtering and deep learning that increased user engagement by 40% and improved recommendation relevance."),
                ("How do you approach debugging ML models?", "I systematically check data quality, validate preprocessing, analyze model behavior with visualizations, conduct ablation studies, and test on multiple datasets."),
            ]
        },
        "cloud architect": {
            "technical": [
                ("What are the main benefits of cloud computing?", "Benefits include scalability, cost-efficiency, flexibility, global reach, automatic backups, disaster recovery, and reduced infrastructure management overhead."),
                ("Explain the difference between IaaS, PaaS, and SaaS.", "IaaS (Infrastructure) provides computing resources. PaaS (Platform) provides development platforms. SaaS (Software) provides ready-to-use applications. Each offers different levels of control and management."),
                ("What is auto-scaling and how does it work?", "Auto-scaling automatically adjusts computing resources based on demand. It increases capacity during high traffic and reduces it during low traffic, optimizing costs."),
                ("How would you design a highly available system?", "Include redundancy, load balancing, multi-region deployment, automated failover, health checks, and disaster recovery planning to ensure continuous operation."),
                ("What are the key security considerations for cloud architecture?", "Consider identity management, encryption, network segmentation, compliance requirements, audit logging, and regular security assessments."),
            ],
            "hr": [
                ("Why are you interested in this Cloud Architect position with {experience} years of experience?", "I'm passionate about designing scalable, secure cloud solutions that enable business growth. I'm excited to architect enterprise-grade systems."),
                ("Describe a challenging project you worked on.", "I migrated a legacy monolith to microservices on Kubernetes, improving deployment frequency from monthly to daily and reducing infrastructure costs by 35%."),
                ("How do you approach architectural decisions?", "I evaluate trade-offs between cost, performance, security, and maintainability. I involve stakeholders, consider future growth, and choose solutions that align with business goals."),
            ]
        },
        "data engineer": {
            "technical": [
                ("What is ETL and how does it differ from ELT?", "ETL (Extract, Transform, Load) transforms data before loading. ELT (Extract, Load, Transform) loads raw data first, then transforms it, useful for cloud data warehouses."),
                ("Explain the CAP theorem and its implications.", "The CAP theorem states that distributed systems can guarantee at most two of: Consistency, Availability, or Partition tolerance. Understanding trade-offs is crucial for system design."),
                ("What is data normalization and why is it important?", "Normalization organizes data to minimize redundancy and dependency. It improves data integrity, reduces storage, and makes updates more efficient."),
                ("How would you handle large-scale data processing?", "Use distributed computing frameworks like Spark or Hadoop, implement partitioning strategies, optimize queries, and consider data compression and caching."),
                ("What are the differences between SQL and NoSQL databases?", "SQL databases offer ACID compliance and structured schemas. NoSQL databases offer flexibility, horizontal scalability, and better performance for unstructured data."),
            ],
            "hr": [
                ("Why are you interested in this Data Engineer position with {experience} years of experience?", "I'm passionate about building robust data pipelines that provide reliable data to analytics and ML teams. I'm excited to work on data infrastructure at scale."),
                ("Describe a challenging project you worked on.", "I designed and implemented a real-time data pipeline processing 100+ million events daily using Kafka and Spark, reducing latency from hours to minutes."),
                ("How do you ensure data quality in pipelines?", "I implement validation checks, data profiling, schema validation, monitoring, alerting, and maintain comprehensive documentation and testing procedures."),
            ]
        },
        "full stack developer": {
            "technical": [
                ("What is the MVC architecture and how does it work?", "MVC separates Model (data), View (UI), and Controller (logic). This separation improves maintainability, testability, and allows parallel development."),
                ("Explain the difference between REST and GraphQL.", "REST uses multiple endpoints for different resources. GraphQL uses a single endpoint with client-specified queries, reducing over-fetching and under-fetching."),
                ("What is API rate limiting and why is it important?", "Rate limiting restricts API calls from a client within a timeframe. It prevents abuse, ensures fair resource usage, and protects backend services."),
                ("How would you handle authentication and authorization?", "Use tokens (JWT), OAuth, or sessions. Implement role-based access control, secure password storage with hashing, and validate permissions on each request."),
                ("What are the best practices for API versioning?", "Use URL versioning (/v1/, /v2/) or header versioning. Maintain backward compatibility, deprecate old versions gradually, and communicate changes clearly."),
            ],
            "hr": [
                ("Why are you interested in this Full Stack position with {experience} years of experience?", "I enjoy working across the entire technology stack and building complete end-to-end solutions. I'm excited to contribute to all layers of application development."),
                ("Describe a challenging project you worked on.", "I built a real-time e-commerce platform with complex inventory management, supporting 10K concurrent users, using React, Node.js, and PostgreSQL."),
                ("How do you stay updated with web technologies?", "I follow tech blogs, contribute to open-source projects, take courses, and experiment with new frameworks and tools in personal projects."),
            ]
        },
        "cloud engineer": {
            "technical": [
                ("What is a VPC and what does it provide?", "A Virtual Private Cloud (VPC) is an isolated network environment in the cloud. It provides security, control over network topology, and allows private communication between resources."),
                ("Explain load balancing and its benefits.", "Load balancing distributes incoming traffic across multiple servers. It improves availability, performance, and enables horizontal scaling without service interruption."),
                ("What is infrastructure automation and why is it important?", "Infrastructure automation uses code to provision and manage cloud resources. It improves consistency, reduces errors, enables rapid scaling, and facilitates disaster recovery."),
                ("How would you secure a cloud environment?", "Use identity management, encryption at rest and in transit, network segmentation, security groups, VPNs, and regular security assessments."),
                ("What is cost optimization in cloud computing?", "Strategies include right-sizing instances, using reserved instances, implementing auto-scaling, removing unused resources, and monitoring spending patterns."),
            ],
            "hr": [
                ("Why are you interested in this Cloud Engineer position with {experience} years of experience?", "I'm passionate about leveraging cloud technologies to build reliable, scalable infrastructure. I'm excited to optimize cloud operations and reduce costs."),
                ("Describe a challenging project you worked on.", "I redesigned cloud infrastructure to reduce costs by 40% through resource optimization, reserved instance planning, and automation of deployment processes."),
                ("How do you approach cloud cost management?", "I regularly review spending, implement tagging strategies, optimize resource utilization, leverage reserved instances, and educate teams on cost-conscious practices."),
            ]
        },
        "security engineer": {
            "technical": [
                ("What is the difference between symmetric and asymmetric encryption?", "Symmetric encryption uses one key for both encryption and decryption. Asymmetric uses a public key for encryption and private key for decryption."),
                ("Explain the OWASP Top 10 vulnerabilities.", "Critical web vulnerabilities include injection attacks, broken authentication, sensitive data exposure, XML external entities, broken access control, and others that should be prevented."),
                ("What is a SQL injection attack and how can it be prevented?", "SQL injection inserts malicious SQL code into input fields. Prevention includes using parameterized queries, input validation, escaping special characters, and least privilege principles."),
                ("How would you implement a secure password policy?", "Require minimum length, complexity, expiration periods, prevent reuse, implement account lockout after failed attempts, and use strong hashing algorithms."),
                ("What is the principle of least privilege?", "Grant users only the minimum permissions needed to perform their tasks. This limits damage from compromised accounts and reduces attack surface."),
            ],
            "hr": [
                ("Why are you interested in this Security Engineer position with {experience} years of experience?", "I'm passionate about protecting organizations from cyber threats and building secure systems. I'm excited to implement security best practices at scale."),
                ("Describe a challenging security project you worked on.", "I led a comprehensive security audit of the infrastructure, identified 50+ vulnerabilities, and implemented remediation strategies, reducing risk exposure by 80%."),
                ("How do you stay updated with security threats?", "I follow security blogs, participate in CTF competitions, obtain relevant certifications, and regularly review security advisories and threat intelligence."),
            ]
        },
        "mobile developer": {
            "technical": [
                ("What is the difference between native and cross-platform mobile development?", "Native apps are built for specific platforms with better performance and native features. Cross-platform apps run on multiple platforms with one codebase but less performance."),
                ("Explain the Android/iOS app lifecycle.", "Mobile apps go through states: launch, resume, pause, stop, and destroy. Managing lifecycle methods ensures proper resource management and user experience."),
                ("What is responsive design in mobile development?", "Design apps to work on various screen sizes using flexible layouts, scalable assets, and relative sizing. This ensures good UX across different devices."),
                ("How would you handle offline data synchronization?", "Store data locally with SQLite or Realm, implement sync queues for offline changes, use conflict resolution strategies, and sync when connection is restored."),
                ("What are best practices for mobile app performance?", "Optimize images and assets, minimize network requests, implement caching, use lazy loading, profile memory usage, and avoid UI blocking operations."),
            ],
            "hr": [
                ("Why are you interested in this Mobile Developer position with {experience} years of experience?", "I'm passionate about creating mobile experiences that users love. I'm excited to develop apps that are intuitive, performant, and impact millions of users."),
                ("Describe a challenging app you developed.", "I built a popular social networking app with 100K+ downloads, implementing real-time messaging, offline support, and complex UI patterns."),
                ("How do you approach mobile app testing?", "I use both automated testing and manual testing, test on multiple devices and OS versions, implement CI/CD for mobile, and gather user feedback continuously."),
            ]
        },
        "database administrator": {
            "technical": [
                ("What is database indexing and how does it improve performance?", "Indexing creates data structures for faster lookups. B-tree indexes speed up searches but slow writes. Proper indexing balances query and write performance."),
                ("Explain database backup and recovery strategies.", "Implement full backups, incremental backups, and point-in-time recovery. Test recovery procedures regularly and maintain offsite backups for disaster recovery."),
                ("What is database replication and when should it be used?", "Replication copies data across multiple servers. It's used for high availability, disaster recovery, load distribution, and reporting without affecting primary systems."),
                ("How would you optimize database queries?", "Analyze execution plans, create appropriate indexes, write efficient SQL, normalize schemas, use caching, and avoid N+1 query problems."),
                ("What is ACID compliance and why is it important?", "ACID (Atomicity, Consistency, Isolation, Durability) ensures reliable transactions. Atomicity ensures all-or-nothing execution. Consistency maintains data integrity. Isolation prevents conflicts. Durability ensures persistence."),
            ],
            "hr": [
                ("Why are you interested in this DBA position with {experience} years of experience?", "I'm passionate about ensuring data reliability, security, and optimal performance. I'm excited to manage databases that support critical business operations."),
                ("Describe a challenging database problem you solved.", "I diagnosed and resolved a critical performance issue affecting 10K users by implementing strategic indexing and query optimization, reducing response time by 70%."),
                ("How do you approach database maintenance?", "I implement regular backups, monitor performance metrics, perform index maintenance, update statistics, conduct capacity planning, and maintain detailed documentation."),
            ]
        },
        "backend developer": {
            "technical": [
                ("What is a RESTful API and what principles guide its design?", "REST uses HTTP methods (GET, POST, PUT, DELETE) for resource operations. Principles include statelessness, uniform interface, cacheability, and client-server architecture."),
                ("Explain the difference between synchronous and asynchronous programming.", "Synchronous blocks execution until completion. Asynchronous allows non-blocking operations, enabling better concurrency and responsiveness, using callbacks or async/await."),
                ("What is caching and what caching strategies exist?", "Caching stores frequently accessed data for faster retrieval. Strategies include in-memory caching, database query caching, HTTP caching, and CDN caching."),
                ("How would you handle background jobs and task queues?", "Use message queues like RabbitMQ or Kafka, implement job workers, set retry policies, monitor job execution, and ensure idempotency."),
                ("What is API authentication and what methods exist?", "Authentication verifies identity. Methods include API keys, JWT tokens, OAuth 2.0, and session-based auth. Choose based on security requirements and use case."),
            ],
            "hr": [
                ("Why are you interested in this Backend Developer position with {experience} years of experience?", "I'm passionate about building robust, scalable backend systems that power modern applications. I'm excited to solve complex technical challenges."),
                ("Describe a challenging backend project you worked on.", "I architected a payment processing system handling 1K transactions/sec with 99.99% uptime, implementing comprehensive error handling and monitoring."),
                ("How do you approach system design problems?", "I consider scalability, reliability, performance, and cost. I analyze trade-offs, discuss with stakeholders, and iteratively refine designs based on requirements."),
            ]
        },
        "frontend developer": {
            "technical": [
                ("What is the difference between relative and absolute positioning in CSS?", "Relative positioning moves an element relative to its normal position. Absolute positioning removes it from flow and positions it relative to nearest positioned ancestor."),
                ("Explain event delegation in JavaScript.", "Event delegation attaches handlers to parent elements to handle events from child elements. This improves performance for dynamic elements and reduces memory usage."),
                ("What is the purpose of bundlers like Webpack?", "Bundlers combine multiple files and dependencies into optimized bundles. They handle code splitting, minification, tree-shaking, and asset management."),
                ("How would you optimize frontend performance?", "Minimize bundle size, implement code splitting, use lazy loading, optimize images, enable caching, use CDNs, minimize critical rendering path, and monitor metrics."),
                ("What is the difference between inheritance and composition in JavaScript?", "Inheritance uses prototypes or classes. Composition combines objects with specific responsibilities. Composition is often more flexible and easier to maintain."),
            ],
            "hr": [
                ("Why are you interested in this Frontend Developer position with {experience} years of experience?", "I'm passionate about creating beautiful, intuitive user interfaces and ensuring great user experiences. I'm excited to work on engaging frontend applications."),
                ("Describe a challenging frontend project you worked on.", "I rebuilt a legacy dashboard with React, implementing real-time data visualization, reducing load time by 60%, and improving user satisfaction scores significantly."),
                ("How do you ensure frontend code quality?", "I use linting, testing (unit and integration), code reviews, type checking with TypeScript, and maintain comprehensive component documentation."),
            ]
        },
        "solution architect": {
            "technical": [
                ("What is the role of a solution architect?", "A solution architect designs IT solutions aligned with business requirements. They evaluate technologies, define architectures, manage trade-offs, and ensure successful implementations."),
                ("How would you approach designing a system for a startup?", "Balance cost, scalability, and simplicity. Start with monolithic architecture, identify scaling bottlenecks, and refactor to microservices when needed."),
                ("What is the difference between horizontal and vertical scaling?", "Horizontal scaling adds more servers (cloud-friendly, distributes load). Vertical scaling upgrades existing servers (simpler but limited, single point of failure)."),
                ("How would you evaluate technology for a project?", "Consider requirements, team expertise, community support, cost, scalability, security, vendor lock-in, and long-term viability."),
                ("What is the importance of documentation in architecture?", "Documentation ensures knowledge transfer, facilitates decision-making, provides onboarding guidance, enables governance, and supports future maintenance and modifications."),
            ],
            "hr": [
                ("Why are you interested in this Solution Architect position with {experience} years of experience?", "I'm passionate about aligning technology with business goals and solving complex problems strategically. I'm excited to lead architecture initiatives."),
                ("Describe a complex solution you architected.", "I designed a multi-region cloud solution supporting 50M+ users with global presence, implementing disaster recovery and achieving 99.99% SLA."),
                ("How do you communicate technical concepts to non-technical stakeholders?", "I use diagrams, analogies, business language, and focus on business value rather than technical details. I tailor explanations to audience expertise."),
            ]
        },
        "ai engineer": {
            "technical": [
                ("What is the difference between AI, machine learning, and deep learning?", "AI is broad intelligence simulation. ML is learning from data. DL is ML using neural networks with multiple layers for complex patterns."),
                ("Explain transformer models and their significance.", "Transformers use self-attention mechanisms for parallel processing. They're the foundation of models like BERT and GPT, revolutionizing NLP."),
                ("What is prompt engineering and why is it important?", "Prompt engineering crafts effective inputs for AI models. Well-designed prompts improve output quality, relevance, and reduce hallucinations."),
                ("How would you evaluate AI model performance?", "Use metrics relevant to the task: accuracy, precision, recall for classification; BLEU, ROUGE for NLP. Evaluate on diverse datasets and with human judgment."),
                ("What are the ethical considerations in AI development?", "Address bias, fairness, transparency, privacy, accountability, and environmental impact. Ensure responsible AI development with stakeholder alignment."),
            ],
            "hr": [
                ("Why are you interested in this AI Engineer position with {experience} years of experience?", "I'm passionate about developing intelligent systems that solve real problems. I'm excited to work on cutting-edge AI projects with societal impact."),
                ("Describe a challenging AI project you worked on.", "I developed a conversational AI system serving 100K+ daily users, improving response relevance through fine-tuning and implementing comprehensive safety measures."),
                ("How do you approach AI model development?", "I start with problem definition, gather quality data, iterate on models, validate thoroughly, consider ethical implications, and focus on explainability."),
            ]
        },
        "qa engineer": {
            "technical": [
                ("What is the difference between functional and non-functional testing?", "Functional testing verifies features work as specified. Non-functional testing checks performance, security, usability, and other quality attributes."),
                ("Explain the testing pyramid concept.", "Unit tests form the base (fast, cheap). Integration tests are in the middle. End-to-end tests form the top (slow, expensive). Prioritize lower levels."),
                ("What is continuous integration and its benefits?", "CI automatically tests code changes frequently. Benefits include early bug detection, reduced integration issues, faster feedback, and improved code quality."),
                ("How would you approach test automation?", "Choose testable areas, select appropriate tools, maintain test code quality, implement CI/CD integration, and balance automation with manual testing."),
                ("What is the difference between black-box and white-box testing?", "Black-box tests systems without internal knowledge (functional testing). White-box tests with code understanding (unit, integration testing)."),
            ],
            "hr": [
                ("Why are you interested in this QA Engineer position with {experience} years of experience?", "I'm passionate about ensuring software quality and preventing bugs. I'm excited to implement robust testing strategies and improve product reliability."),
                ("Describe a challenging quality issue you identified.", "I discovered a critical race condition affecting payment processing that would have cost the company millions. I built automated tests to prevent recurrence."),
                ("How do you approach test strategy for complex systems?", "I analyze requirements, identify risks, design comprehensive test plans, balance automated and manual testing, and focus on high-impact scenarios."),
            ]
        },
        "blockchain developer": {
            "technical": [
                ("What is blockchain and how does it work?", "Blockchain is a distributed ledger of cryptographically linked blocks. Each block contains transactions and a hash of the previous block, ensuring immutability."),
                ("Explain the difference between public and private blockchains.", "Public blockchains are decentralized and open. Private blockchains are restricted to authorized participants and offer more control and privacy."),
                ("What is a smart contract and how is it executed?", "Smart contracts are self-executing code on blockchain. They execute automatically when conditions are met, removing intermediaries and ensuring transparency."),
                ("Explain consensus mechanisms like Proof of Work and Proof of Stake.", "PoW requires computational work to validate blocks (secure but energy-intensive). PoS relies on stake ownership (more efficient and accessible)."),
                ("What are the security considerations for blockchain applications?", "Address reentrancy attacks, integer overflow/underflow, access control issues, and external call vulnerabilities. Implement comprehensive testing and audits."),
            ],
            "hr": [
                ("Why are you interested in this Blockchain Developer position with {experience} years of experience?", "I'm passionate about decentralized systems and their potential to transform industries. I'm excited to build secure, transparent blockchain solutions."),
                ("Describe a blockchain project you developed.", "I architected a supply chain tracking system on Ethereum, enabling transparent tracking of products from manufacture to delivery, serving 50+ enterprises."),
                ("How do you approach smart contract security?", "I follow best practices, conduct thorough testing, perform security audits, stay updated on vulnerabilities, and implement access controls carefully."),
            ]
        },
        "product manager": {
            "technical": [
                ("What is product-market fit and how do you achieve it?", "PMF is when a product solves a market's needs. Achieve it through customer research, iterative development, metrics analysis, and continuous refinement."),
                ("Explain the product development lifecycle.", "Stages include ideation, validation, development, launch, and iteration. Each stage involves stakeholder collaboration, data analysis, and decision-making."),
                ("How would you prioritize features for development?", "Use frameworks like RICE (Reach, Impact, Confidence, Effort). Balance customer value, strategic alignment, technical feasibility, and business goals."),
                ("What metrics matter most for product success?", "Consider user engagement, retention, conversion, customer satisfaction, revenue, and business impact. Choose metrics aligned with product goals."),
                ("How do you approach competitive analysis?", "Identify competitors, analyze their strengths/weaknesses, understand market positioning, identify opportunities, and differentiate your product strategy."),
            ],
            "hr": [
                ("Why are you interested in this Product Manager position with {experience} years of experience?", "I'm passionate about building products that users love and achieving business impact. I'm excited to drive product strategy and growth."),
                ("Describe a successful product launch you managed.", "I launched a new feature that increased user engagement by 50%, drove 20% revenue growth, and became the company's most requested capability within 6 months."),
                ("How do you work with engineering and design teams?", "I maintain clear communication, set realistic timelines, involve teams in decision-making, gather technical and design insights, and support team success."),
            ]
        },
        "network engineer": {
            "technical": [
                ("What is the OSI model and what does each layer do?", "7 layers: Physical (cables), Data Link (switches), Network (routing), Transport (TCP/UDP), Session, Presentation, Application. Each handles specific functions."),
                ("Explain the difference between TCP and UDP.", "TCP is reliable, ordered, connection-oriented, slower. UDP is fast, connectionless, unreliable but lower overhead. Choose based on requirements."),
                ("What is subnetting and how does it work?", "Subnetting divides networks using subnet masks. It improves organization, security, and efficiency by creating logical network divisions."),
                ("How would you design a secure network architecture?", "Use firewalls, VLANs, network segmentation, access controls, intrusion detection, encrypted tunnels, and DMZ for public services."),
                ("What is BGP and its role in routing?", "Border Gateway Protocol manages routing between autonomous systems on the internet. It determines best paths for data transmission between networks."),
            ],
            "hr": [
                ("Why are you interested in this Network Engineer position with {experience} years of experience?", "I'm passionate about designing robust, secure networks that reliably connect organizations. I'm excited to solve complex networking challenges."),
                ("Describe a challenging network issue you resolved.", "I diagnosed and resolved a recurring network bottleneck affecting office productivity, implementing QoS policies and network optimization that improved performance by 60%."),
                ("How do you approach network monitoring and maintenance?", "I implement comprehensive monitoring, conduct regular maintenance, analyze performance data, plan capacity, and maintain detailed documentation."),
            ]
        },
        "systems administrator": {
            "technical": [
                ("What is the role of a systems administrator?", "SysAdmins manage servers, networks, and infrastructure. They ensure uptime, security, performance, user support, and handle troubleshooting and maintenance."),
                ("Explain backup strategies and recovery objectives.", "Use full, incremental, differential backups. Define RPO (recovery point objective) and RTO (recovery time objective) based on business criticality."),
                ("What is user access management and why is it important?", "Manage user identities, permissions, and roles. Ensure least privilege access, audit access changes, and revoke access promptly when needed."),
                ("How would you optimize server performance?", "Monitor resources, identify bottlenecks, optimize configurations, implement caching, balance loads, and upgrade hardware when necessary."),
                ("What is the importance of patch management?", "Regular patching fixes security vulnerabilities and bugs. Implement automated patching where possible while testing before production deployment."),
            ],
            "hr": [
                ("Why are you interested in this Systems Administrator position with {experience} years of experience?", "I'm passionate about keeping systems running smoothly and reliably. I'm excited to manage critical infrastructure and support organizational technology needs."),
                ("Describe a complex infrastructure challenge you solved.", "I migrated 100+ servers to a new data center with zero downtime, implementing comprehensive change management and automation."),
                ("How do you handle on-call emergencies?", "I respond quickly, triage issues systematically, communicate status, implement fixes, and document incidents for future prevention."),
            ]
        },
    }

    @staticmethod
    def _parse_response(text: str) -> List[InterviewCategory]:
        """Parse the API response into structured format."""
        categories = []
        lines = text.strip().split('\n')
        
        current_category = None
        current_questions = []
        current_question = None
        
        for line in lines:
            line = line.strip()
            
            if not line:
                continue
                
            # Check for category headers (TECHNICAL QUESTIONS, HR QUESTIONS, etc.)
            if 'QUESTIONS:' in line:
                # Save previous category if exists
                if current_category and current_questions:
                    categories.append(InterviewCategory(
                        category=current_category,
                        items=current_questions
                    ))
                
                current_category = line.replace(':', '').strip()
                current_questions = []
                current_question = None
                
            # Check for questions
            elif line.startswith('Question'):
                # Save previous question if exists
                if current_question and current_question.get('question'):
                    current_questions.append(QuestionAnswer(
                        question=current_question['question'],
                        answer=current_question.get('answer', '')
                    ))
                
                # Extract question number and text
                current_question = {
                    'question': line.replace('Question', '').strip().lstrip('0123456789:. '),
                    'answer': ''
                }
                
            # Check for answers
            elif line.startswith('Answer:') and current_question:
                current_question['answer'] = line.replace('Answer:', '').strip()
        
        # Add the last question
        if current_question and current_question.get('question'):
            current_questions.append(QuestionAnswer(
                question=current_question['question'],
                answer=current_question.get('answer', '')
            ))
        
        # Add the last category
        if current_category and current_questions:
            categories.append(InterviewCategory(
                category=current_category,
                items=current_questions
            ))
        
        return categories
    
    @staticmethod
    def _generate_mock_data(role: str, experience: int) -> str:
        """Generate role-specific mock data."""
        role_lower = role.lower()
        
        # Find matching role
        questions = InterviewService.ROLE_SPECIFIC_QUESTIONS.get(role_lower)
        
        if not questions:
            # Default to the provided role if not in dictionary
            questions = InterviewService.ROLE_SPECIFIC_QUESTIONS.get("python")
        
        mock_text = "TECHNICAL QUESTIONS:\n\n"
        
        for i, (q, a) in enumerate(questions.get("technical", []), 1):
            mock_text += f"Question {i}: {q}\n"
            mock_text += f"Answer: {a}\n\n"
        
        mock_text += "HR QUESTIONS:\n\n"
        
        for i, (q, a) in enumerate(questions.get("hr", []), 1):
            mock_text += f"Question {i}: {q.format(experience=experience)}\n"
            mock_text += f"Answer: {a.format(experience=experience)}\n\n"
        
        return mock_text

    @staticmethod
    def generate_questions(role: str, experience: int) -> List[InterviewCategory]:

        prompt = f"""
        You are an expert technical interviewer.

        Generate:

        1. Five technical questions
        2. Three HR questions
        3. Answers for each question

        Role: {role}
        Experience: {experience} years

        Format each as:
        Question X: [question text]
        Answer: [answer text]

        Start with "TECHNICAL QUESTIONS:" and then "HR QUESTIONS:"
        """

        try:
            response = model.generate_content(prompt)
            return InterviewService._parse_response(response.text)
        except Exception as e:
            # Return role-specific mock data if API call fails
            mock_text = InterviewService._generate_mock_data(role, experience)
            return InterviewService._parse_response(mock_text)