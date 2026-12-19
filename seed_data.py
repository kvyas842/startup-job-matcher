"""
seed_data.py - Fill the database with fictional startups, jobs and skills.

Run it once:   python seed_data.py
It DROPS and recreates all tables, so running it again gives a fresh start.
All companies, people and emails are made up (emails use the reserved
example.com domain, which can never belong to a real company).
"""
from datetime import date, timedelta

from app import create_app
from models import Company, Job, Skill, db

# ---------------------------------------------------------------------------
# 80 skills: (canonical name, aliases). Names are shown to the user exactly
# like this; matching always happens in lowercase.
# ---------------------------------------------------------------------------
SKILLS = [
    # Programming languages
    ("Python", "python3"), ("Java", "core java"), ("JavaScript", "js, ecmascript, es6"),
    ("TypeScript", "ts"), ("C++", "cpp"), ("C#", "c sharp, csharp"),
    ("Golang", "go lang"), ("Rust", ""), ("Kotlin", ""), ("Swift", ""),
    ("PHP", ""), ("Ruby", ""), ("Dart", ""), ("Scala", ""),
    # Web front end and APIs
    ("HTML", "html5"), ("CSS", "css3"), ("React", "react.js, reactjs"),
    ("Angular", "angularjs, angular.js"), ("Vue.js", "vue, vuejs"), ("Next.js", "nextjs"),
    ("Node.js", "nodejs"), ("Express.js", "expressjs"), ("Bootstrap", ""),
    ("Tailwind CSS", "tailwind, tailwindcss"), ("jQuery", ""), ("Redux", ""),
    ("GraphQL", ""), ("REST API", "rest apis, restful, restful api, restful apis"),
    # Back-end frameworks
    ("Flask", ""), ("Django", "django rest framework, drf"), ("FastAPI", "fast api"),
    ("Spring Boot", "springboot"), ("Laravel", ""), ("Ruby on Rails", "rails, ror"),
    (".NET", "dotnet, asp.net"),
    # Databases
    ("SQL", ""), ("MySQL", ""), ("PostgreSQL", "postgres, psql"), ("MongoDB", "mongo"),
    ("SQLite", ""), ("Redis", ""), ("Firebase", ""), ("Elasticsearch", "elastic search"),
    # Data and machine learning
    ("Machine Learning", "ml"), ("Deep Learning", ""), ("Data Analysis", "data analytics"),
    ("Pandas", ""), ("NumPy", ""), ("Scikit-learn", "sklearn, scikit learn"),
    ("TensorFlow", "keras"), ("PyTorch", "torch"), ("NLP", "natural language processing"),
    ("Computer Vision", "opencv"), ("Power BI", "powerbi"), ("Tableau", ""),
    ("Excel", "ms excel, microsoft excel"), ("Statistics", "statistical analysis"),
    # DevOps and cloud
    ("Git", ""), ("GitHub", ""), ("Docker", ""), ("Kubernetes", "k8s"),
    ("AWS", "amazon web services"), ("Azure", "microsoft azure"),
    ("Google Cloud", "gcp, google cloud platform"), ("Linux", "unix, ubuntu"),
    ("CI/CD", "ci cd, continuous integration, github actions"), ("Jenkins", ""),
    # Mobile
    ("Android", "android studio"), ("Flutter", ""), ("React Native", ""),
    # Testing, design, process and fundamentals
    ("Unit Testing", "pytest, junit, jest"), ("Selenium", ""), ("Figma", ""),
    ("UI/UX Design", "ui/ux, ui design, ux design, user experience"),
    ("Agile", "scrum"), ("Jira", ""), ("Data Structures", "dsa, data structures and algorithms"),
    ("Algorithms", ""), ("OOP", "object oriented programming, object-oriented programming"),
    ("Communication", "communication skills"),
]

# ---------------------------------------------------------------------------
# 20 fictional startups:
# (name, industry, location, hr_name, description)
# ---------------------------------------------------------------------------
COMPANIES = [
    ("PixelForge Labs", "Design Tools", "Bengaluru", "Ananya Rao",
     "Builds collaborative design tools for small product teams."),
    ("GreenRoute Logistics", "Logistics", "Pune", "Rahul Mehta",
     "Route-optimisation software that cuts delivery fuel costs."),
    ("MediTrack Health", "HealthTech", "Hyderabad", "Sneha Iyer",
     "Digital health records and appointment booking for clinics."),
    ("FinNest", "FinTech", "Mumbai", "Arjun Kapoor",
     "A savings and budgeting app for first-time earners."),
    ("LearnLoop", "EdTech", "Delhi NCR", "Priya Sharma",
     "Bite-sized coding lessons with instant feedback."),
    ("AgriSense", "AgriTech", "Ahmedabad", "Vikram Patel",
     "Soil and weather sensors that help farmers plan irrigation."),
    ("CloudKite", "Cloud Infrastructure", "Bengaluru", "Neha Joshi",
     "Managed Kubernetes hosting for growing SaaS companies."),
    ("ShopSwift", "E-commerce", "Mumbai", "Karan Malhotra",
     "Quick-commerce platform for neighbourhood stores."),
    ("VoiceBridge AI", "Artificial Intelligence", "Chennai", "Divya Nair",
     "Speech recognition for Indian languages."),
    ("SecureNest", "Cybersecurity", "Pune", "Aditya Kulkarni",
     "Security monitoring dashboards for small businesses."),
    ("TripTale", "Travel", "Remote", "Meera Pillai",
     "Plans group trips and splits costs automatically."),
    ("BuildBlock", "PropTech", "Hyderabad", "Rohan Reddy",
     "Project management software for construction sites."),
    ("DataDiya", "Analytics", "Ahmedabad", "Kavya Shah",
     "Self-serve analytics dashboards for retail chains."),
    ("QuickHire", "HR Tech", "Delhi NCR", "Siddharth Verma",
     "Skill-based hiring platform for startups."),
    ("Playnest Games", "Gaming", "Bengaluru", "Isha Banerjee",
     "Casual multiplayer mobile games."),
    ("EcoWatt", "Clean Energy", "Chennai", "Harish Kumar",
     "Smart meters and apps that track home energy use."),
    ("CodeCrate", "Developer Tools", "Remote", "Tanvi Desai",
     "Code review automation for open-source projects."),
    ("FoodFleet", "FoodTech", "Mumbai", "Nikhil Jain",
     "Cloud-kitchen ordering and delivery software."),
    ("LegalLeaf", "LegalTech", "Pune", "Pooja Ghosh",
     "Contract templates and e-signing for freelancers."),
    ("UrbanPulse", "Smart Cities", "Bengaluru", "Manish Gupta",
     "Traffic and air-quality data platform for city planners."),
]

# ---------------------------------------------------------------------------
# 40 jobs, two per company (index into COMPANIES):
# (company_index, title, job_type, experience_level, required_skills, description)
# The job's location is the company's location.
# ---------------------------------------------------------------------------
JOBS = [
    (0, "Frontend Developer Intern", "internship", "fresher", "HTML, CSS, JavaScript, React, Git",
     "Build UI components for our design editor and fix layout bugs."),
    (0, "UI/UX Designer", "full-time", "junior", "Figma, UI/UX Design, HTML, CSS, Communication",
     "Design user flows and high-fidelity screens for new features."),
    (1, "Backend Developer", "full-time", "junior", "Python, Django, PostgreSQL, REST API, Git",
     "Develop APIs that power our route-planning engine."),
    (1, "Data Analyst Intern", "internship", "fresher", "SQL, Excel, Python, Pandas, Data Analysis",
     "Analyse delivery data and build weekly performance reports."),
    (2, "Full Stack Developer", "full-time", "mid", "React, Node.js, MongoDB, Express.js, Docker, AWS",
     "Own features end to end on our clinic management platform."),
    (2, "QA Engineer Intern", "internship", "fresher", "Selenium, Python, Unit Testing, Agile, Jira",
     "Write automated tests for our web and mobile apps."),
    (3, "Android Developer", "full-time", "junior", "Kotlin, Android, Firebase, Git, REST API",
     "Build new screens and features for our budgeting app."),
    (3, "Backend Intern", "internship", "fresher", "Java, Spring Boot, MySQL, Git, OOP",
     "Help build secure transaction APIs."),
    (4, "Python Developer Intern", "internship", "fresher", "Python, Flask, SQL, HTML, Git",
     "Build features for our lesson authoring tool."),
    (4, "Content Engineer", "full-time", "junior", "Python, JavaScript, Data Structures, Algorithms, Communication",
     "Write coding exercises and the automated checks that grade them."),
    (5, "IoT Data Engineer", "full-time", "junior", "Python, SQL, AWS, Pandas, Linux",
     "Build pipelines that ingest sensor data from farms."),
    (5, "Machine Learning Intern", "internship", "fresher", "Python, Machine Learning, Scikit-learn, Pandas, NumPy",
     "Train models that predict crop water needs."),
    (6, "DevOps Engineer", "full-time", "mid", "Docker, Kubernetes, AWS, Linux, CI/CD, Golang",
     "Automate deployments and keep our clusters healthy."),
    (6, "Cloud Support Intern", "internship", "fresher", "Linux, Git, Docker, Python, Communication",
     "Help customers debug their deployments."),
    (7, "React Developer", "full-time", "junior", "React, JavaScript, TypeScript, Redux, CSS",
     "Build the storefront experience used by thousands of shoppers."),
    (7, "Web Developer Intern", "internship", "fresher", "HTML, CSS, JavaScript, Bootstrap, PHP",
     "Maintain merchant landing pages and admin tools."),
    (8, "NLP Engineer", "full-time", "mid", "Python, NLP, PyTorch, Deep Learning, Machine Learning",
     "Improve our speech-to-text models for regional languages."),
    (8, "AI Research Intern", "internship", "fresher", "Python, Deep Learning, TensorFlow, NumPy, Statistics",
     "Run experiments on new model architectures."),
    (9, "Security Analyst Intern", "internship", "fresher", "Linux, Python, SQL, Communication, Git",
     "Review alerts and write detection rules."),
    (9, "Backend Engineer", "full-time", "junior", "Golang, PostgreSQL, Docker, REST API, Redis",
     "Build the high-throughput log ingestion service."),
    (10, "Flutter Developer", "full-time", "junior", "Flutter, Dart, Firebase, Git, REST API",
     "Build our cross-platform trip planning app."),
    (10, "Marketing Tech Intern", "internship", "fresher", "HTML, CSS, Excel, Communication, Data Analysis",
     "Run email campaigns and track their results."),
    (11, "Full Stack Intern", "internship", "fresher", "JavaScript, Node.js, React, MongoDB, Git",
     "Ship small features across our web dashboard."),
    (11, ".NET Developer", "full-time", "junior", ".NET, C#, SQL, Azure, REST API",
     "Build integrations with construction ERP systems."),
    (12, "Data Analyst", "full-time", "junior", "SQL, Power BI, Excel, Python, Statistics",
     "Turn retail sales data into dashboards for store managers."),
    (12, "BI Intern", "internship", "fresher", "Tableau, SQL, Excel, Data Analysis, Communication",
     "Build reports and clean data sets."),
    (13, "Django Developer", "full-time", "junior", "Python, Django, PostgreSQL, Docker, Git",
     "Build candidate assessment features."),
    (13, "Frontend Intern", "internship", "fresher", "HTML, CSS, JavaScript, Vue.js, Git",
     "Improve our recruiter dashboard."),
    (14, "Game Developer", "full-time", "junior", "C#, C++, OOP, Algorithms, Git",
     "Build gameplay systems for our next mobile title."),
    (14, "Backend Intern", "internship", "fresher", "Node.js, Express.js, Redis, MongoDB, JavaScript",
     "Help build multiplayer matchmaking services."),
    (15, "IoT Software Engineer", "full-time", "junior", "Python, C++, Linux, MySQL, Git",
     "Write firmware services and data APIs for smart meters."),
    (15, "Data Science Intern", "internship", "fresher", "Python, Pandas, Machine Learning, Statistics, SQL",
     "Forecast household energy usage."),
    (16, "Developer Tools Engineer", "full-time", "mid", "TypeScript, Node.js, GitHub, CI/CD, Docker",
     "Build bots that review pull requests automatically."),
    (16, "Open Source Intern", "internship", "fresher", "Python, Git, GitHub, Unit Testing, Linux",
     "Contribute to our open-source linters and docs."),
    (17, "Backend Developer", "full-time", "junior", "Java, Spring Boot, PostgreSQL, Kubernetes, REST API",
     "Build the ordering and kitchen dispatch services."),
    (17, "React Native Intern", "internship", "fresher", "React Native, JavaScript, Firebase, Git, CSS",
     "Build features for our delivery partner app."),
    (18, "Full Stack Developer", "full-time", "junior", "PHP, Laravel, MySQL, JavaScript, Bootstrap",
     "Build contract editing and e-sign features."),
    (18, "Python Intern", "internship", "fresher", "Python, FastAPI, SQL, Git, REST API",
     "Build document generation APIs."),
    (19, "Computer Vision Engineer", "full-time", "mid", "Python, Computer Vision, PyTorch, Deep Learning, Docker",
     "Detect traffic patterns from city camera feeds."),
    (19, "Data Engineering Intern", "internship", "fresher", "Python, SQL, Pandas, Google Cloud, Git",
     "Build pipelines for air-quality sensor data."),
]


def slugify(name):
    """'PixelForge Labs' -> 'pixelforgelabs' (used for fake websites/emails)."""
    return "".join(ch for ch in name.lower() if ch.isalnum())


def seed():
    app = create_app()
    with app.app_context():
        # Start from a clean slate every time.
        db.drop_all()
        db.create_all()

        # 1) Skills
        for name, aliases in SKILLS:
            db.session.add(Skill(name=name, aliases=aliases))

        # 2) Companies
        companies = []
        for name, industry, location, hr_name, desc in COMPANIES:
            slug = slugify(name)
            company = Company(
                name=name, industry=industry, location=location,
                website="https://%s.example.com" % slug,
                hr_name=hr_name, hr_email="hr@%s.example.com" % slug,
                description=desc,
            )
            db.session.add(company)
            companies.append(company)
        db.session.flush()  # gives each company its id before we create jobs

        # 3) Jobs, with posted dates spread over the last ~2 months
        for i, (ci, title, job_type, level, skills, desc) in enumerate(JOBS):
            company = companies[ci]
            db.session.add(Job(
                company_id=company.id, title=title, location=company.location,
                job_type=job_type, experience_level=level, required_skills=skills,
                description="%s You will work closely with a small team, learn fast "
                            "and see your work reach real users. Required skills: %s."
                            % (desc, skills),
                posted_date=date.today() - timedelta(days=(i * 3) % 60),
            ))

        db.session.commit()
        print("Seeded %d skills, %d companies, %d jobs."
              % (Skill.query.count(), Company.query.count(), Job.query.count()))


if __name__ == "__main__":
    seed()
