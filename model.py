
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

technical_roles = [
    "AIML",
    "Data Scientist",
    "Data Analyst",
    "Backend Developer",
    "Frontend Developer",
    "Full Stack Python Developer",
    "Full Stack Java Developer",
    "Mobile Developer",
    "Game Developer",
    "Web Developer"
]

DATASET_PATH = Path(__file__).with_name("Candidate job role.csv")

if not DATASET_PATH.exists():
    raise FileNotFoundError(
        "Candidate job role.csv was not found. "
        "Keep it in the same folder as model.py."
    )

data = pd.read_csv(DATASET_PATH)

required_columns = [
    "skills",
    "qualification",
    "experience_level",
    "job_role"
]

missing_columns = [
    column for column in required_columns
    if column not in data.columns
]

if missing_columns:
    raise ValueError(
        f"Dataset is missing required columns: {missing_columns}"
    )

technical_data = data[
    data["job_role"].isin(technical_roles)
].copy()


def show_dataset_info():
    print("\nDATASET INFORMATION")
    print("===================")
    print("Total Rows and Columns:", data.shape)
    print("\nColumn Names:")
    print(data.columns.tolist())
    print("\nFirst 5 Records:")
    print(data.head())
    print("\nMissing Values:")
    print(data.isnull().sum())
    print("\nTotal Missing Values:")
    print(data.isnull().sum().sum())
    print("\nDataset Information:")
    data.info()
    print("\nStatistical Summary:")
    print(data.describe(include="all"))
    print("\nDuplicate Records:", data.duplicated().sum())
    print("\nOriginal Dataset:", data.shape)
    print("Technical Dataset:", technical_data.shape)


def train_ml_model():
    model_data = technical_data[
        required_columns
    ].copy()

    model_data = model_data.dropna(subset=["job_role"])

    if model_data.empty:
        raise ValueError("No valid records found for model training.")

    X = model_data[
        ["skills", "qualification", "experience_level"]
    ].copy()

    y = model_data["job_role"].copy()

    X["skills"] = X["skills"].fillna("").astype(str)
    X["qualification"] = (
        X["qualification"].fillna("Unknown").astype(str)
    )
    X["experience_level"] = (
        X["experience_level"].fillna("Unknown").astype(str)
    )

    class_counts = y.value_counts()

    if len(class_counts) < 2:
        raise ValueError(
            "At least two job-role categories are required for training."
        )

    use_stratify = class_counts.min() >= 2

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y if use_stratify else None
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("skills", TfidfVectorizer(), "skills"),
            (
                "categories",
                OneHotEncoder(handle_unknown="ignore"),
                ["qualification", "experience_level"]
            )
        ]
    )

    model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", LogisticRegression(max_iter=1000))
    ])

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    accuracy = accuracy_score(y_test, y_pred) * 100
    precision = precision_score(
        y_test, y_pred, average="macro", zero_division=0
    ) * 100
    recall = recall_score(
        y_test, y_pred, average="macro", zero_division=0
    ) * 100
    f1 = f1_score(
        y_test, y_pred, average="macro", zero_division=0
    ) * 100

    print("\nMACHINE LEARNING MODEL RESULTS")
    print("==============================")
    print("Training Records:", len(X_train))
    print("Testing Records:", len(X_test))
    print("Train-Test Split: 80:20")
    print("Accuracy:", round(accuracy, 2), "%")
    print("Macro Precision:", round(precision, 2), "%")
    print("Macro Recall:", round(recall, 2), "%")
    print("Macro F1-Score:", round(f1, 2), "%")

    return model


role_skills = {
    "AIML": [
        "Deep Learning", "Machine Learning", "NLP",
        "Python", "TensorFlow"
    ],
    "Data Scientist": [
        "Communication", "Data Science", "Keras",
        "Machine Learning", "NLP", "Python", "R",
        "SQL", "TensorFlow"
    ],
    "Data Analyst": [
        "Data Analysis", "Data Visualization", "Pandas",
        "Python", "R", "SQL", "Statistics", "Tableau"
    ],
    "Backend Developer": [
        "Hibernate", "Java", "Microservices",
        "Problem Solving", "REST APIs", "SQL", "Spring"
    ],
    "Frontend Developer": [
        "CSS", "HTML", "JavaScript", "React",
        "Redux", "Teamwork", "TypeScript"
    ],
    "Full Stack Python Developer": [
        "Agile", "Django", "Flask", "JavaScript",
        "PostgreSQL", "Python", "React", "SQL"
    ],
    "Full Stack Java Developer": [
        "AWS", "Angular", "Hibernate", "Java",
        "Microservices", "React", "Spring", "Spring Boot"
    ],
    "Mobile Developer": [
        "Android Development", "Android SDK", "Core Data",
        "Java", "Kotlin", "Objective-C", "REST APIs",
        "Swift", "UI/UX", "Xcode", "iOS", "iOS Development"
    ],
    "Game Developer": [
        "3D Modeling", "C#", "C++", "Game Design",
        "Game Physics", "Teamwork", "Unity",
        "Unreal Engine", "VR", "VR Development"
    ],
    "Web Developer": [
        "Angular", "CSS", "Express", "HTML",
        "JavaScript", "MongoDB", "Node.js", "Vue.js"
    ]
}


related_skill_groups = [
    ["Python", "Django", "Flask"],
    ["Java", "Spring", "Spring Boot", "Hibernate"],
    ["JavaScript", "HTML", "CSS", "TypeScript"],
    ["React", "Redux", "Angular", "Vue.js"],
    ["SQL", "PostgreSQL", "MongoDB"],
    ["C++", "C#", "Java"],
    ["Android Development", "Android SDK", "Kotlin", "Java"],
    ["iOS", "iOS Development", "Swift", "Objective-C"],
    ["REST APIs", "Microservices"],
    ["Machine Learning", "Deep Learning", "NLP"],
    ["Unity", "Unreal Engine", "Game Design", "Game Physics"],
    ["Teamwork", "Communication", "Problem Solving"]
]


role_relatedness = {
    ("Data Analyst", "Data Scientist"): 0.80,
    ("Data Analyst", "AIML"): 0.65,
    ("Data Scientist", "AIML"): 0.90,
    ("AIML", "Data Scientist"): 0.90,
    ("Data Scientist", "Data Analyst"): 0.80,
    ("AIML", "Data Analyst"): 0.65,

    ("Frontend Developer", "Web Developer"): 0.90,
    ("Web Developer", "Frontend Developer"): 0.90,

    ("Frontend Developer", "Full Stack Python Developer"): 0.80,
    ("Full Stack Python Developer", "Frontend Developer"): 0.80,

    ("Backend Developer", "Full Stack Python Developer"): 0.80,
    ("Full Stack Python Developer", "Backend Developer"): 0.80,
    ("Backend Developer", "Full Stack Java Developer"): 0.90,
    ("Full Stack Java Developer", "Backend Developer"): 0.90,

    ("Backend Developer", "Web Developer"): 0.75,
    ("Web Developer", "Backend Developer"): 0.75,

    ("Web Developer", "Full Stack Python Developer"): 0.75,
    ("Full Stack Python Developer", "Web Developer"): 0.85,
    ("Full Stack Java Developer", "Web Developer"): 0.75,
    ("Web Developer", "Full Stack Java Developer"): 0.70,

    ("Game Developer", "Mobile Developer"): 0.65,
    ("Mobile Developer", "Game Developer"): 0.65,
    ("Frontend Developer", "Mobile Developer"): 0.65,
    ("Mobile Developer", "Frontend Developer"): 0.65,
    ("Backend Developer", "Mobile Developer"): 0.55,
    ("Mobile Developer", "Backend Developer"): 0.55,

    ("Game Developer", "Web Developer"): 0.50,
    ("Web Developer", "Game Developer"): 0.35,
    ("Game Developer", "Frontend Developer"): 0.45,
    ("Frontend Developer", "Game Developer"): 0.45
}


def get_role_skills(role):
    return role_skills.get(role, []).copy()


def get_all_skills():
    return sorted({
        skill
        for skills in role_skills.values()
        for skill in skills
    })


def get_role_relatedness(current_role, target_role):
    if current_role == target_role:
        return 1.00

    return role_relatedness.get(
        (current_role, target_role), 0.40
    )


def experience_match(user_experience, target_role):
    scores = {
        "Entry": 60,
        "Mid": 80,
        "Senior": 100
    }

    return scores.get(user_experience, 0)


def education_match(user_qualification, target_role):
    qualification = str(user_qualification).lower()

    if "data science" in qualification:
        if target_role in [
            "Data Scientist", "Data Analyst", "AIML"
        ]:
            return 100
        return 80

    elif "computer science" in qualification:
        return 100

    elif "information technology" in qualification:
        return 95

    elif "software engineering" in qualification:
        return 95

    elif "artificial intelligence" in qualification:
        if target_role == "AIML":
            return 100
        return 85

    return 70


def find_related_skills(current_skills, target_skills):
    current_lookup = {
        skill.lower() for skill in current_skills
    }

    related_skills = set()

    for group in related_skill_groups:
        group_lookup = {
            skill.lower(): skill for skill in group
        }

        current_group_skills = (
            current_lookup & set(group_lookup.keys())
        )

        if current_group_skills:
            for skill in target_skills:
                skill_lower = skill.lower()

                if (
                    skill_lower in group_lookup
                    and skill_lower not in current_lookup
                ):
                    related_skills.add(skill)

    return sorted(related_skills)


def analyze_transition(
    current_role,
    target_role,
    user_experience,
    user_qualification,
    current_skills=None
):
    if current_role not in role_skills:
        raise ValueError("Invalid current role.")

    if target_role not in role_skills:
        raise ValueError("Invalid target role.")

    if current_role == target_role:
        raise ValueError(
            "Current role and target role must be different."
        )

    if current_skills is None:
        current_skills = role_skills[current_role]

    current_skills = set(current_skills)
    target_skills = set(role_skills[target_role])

    common_skills = sorted(
        current_skills.intersection(target_skills)
    )

    related_skills = find_related_skills(
        current_skills, target_skills
    )

    skills_to_learn = sorted(
        target_skills
        - current_skills
        - set(related_skills)
    )

    total_target_skills = len(target_skills)

    exact_points = len(common_skills)
    related_points = len(related_skills) * 0.50

    if total_target_skills > 0:
        skill_match = (
            (exact_points + related_points)
            / total_target_skills
        ) * 100
    else:
        skill_match = 0

    skill_match = round(min(skill_match, 100))

    exp_match = experience_match(
        user_experience, target_role
    )

    edu_match = education_match(
        user_qualification, target_role
    )

    role_match = get_role_relatedness(
        current_role, target_role
    )

    role_match_percentage = round(role_match * 100)

    transition_score = (
        skill_match * 0.40
        + role_match_percentage * 0.30
        + exp_match * 0.15
        + edu_match * 0.15
    )

    transition_score = round(transition_score)

    if transition_score >= 65:
        difficulty = "Easy"
    elif transition_score >= 45:
        difficulty = "Medium"
    else:
        difficulty = "Difficult"

    return {
        "common_skills": common_skills,
        "related_skills": related_skills,
        "skills_to_learn": skills_to_learn,
        "skill_match": skill_match,
        "role_match": role_match_percentage,
        "experience_match": exp_match,
        "education_match": edu_match,
        "transition_score": transition_score,
        "difficulty": difficulty
    }


def create_roadmap(
    current_role,
    target_role,
    skills_to_learn,
    related_skills=None
):
    if related_skills is None:
        related_skills = []

    roadmap = [
        {
            "phase": "Phase 1 - Understand the Target Role",
            "tasks": [
                f"Understand the main skills required for {target_role}.",
                f"Compare the requirements of {target_role} "
                f"with your current {current_role} background."
            ]
        }
    ]

    skill_tasks = []

    for skill in skills_to_learn[:4]:
        skill_tasks.append(
            f"Learn and practice {skill} through small exercises."
        )

    for skill in related_skills[:2]:
        skill_tasks.append(
            f"Strengthen your existing knowledge of {skill}."
        )

    if skill_tasks:
        roadmap.append({
            "phase": "Phase 2 - Build and Strengthen Skills",
            "tasks": skill_tasks
        })
    else:
        roadmap.append({
            "phase": "Phase 2 - Strengthen Your Skills",
            "tasks": [
                "Practice your existing skills.",
                "Work on advanced problems related to the target role."
            ]
        })

    roadmap.append({
        "phase": "Phase 3 - Build a Practical Project",
        "tasks": [
            f"Build a project related to {target_role}.",
            f"Use important {target_role} skills in the project."
        ]
    })

    roadmap.append({
        "phase": "Phase 4 - Prepare for the Target Role",
        "tasks": [
            f"Practice interview questions for {target_role}.",
            "Improve your resume and practical portfolio."
        ]
    })

    return roadmap


def get_main_recommendation(
    current_role,
    target_role,
    skills_to_learn
):
    if not skills_to_learn:
        return (
            f"You already have a strong skill base for {target_role}. "
            "Focus on projects, practical experience and interview preparation."
        )

    if len(skills_to_learn) <= 2:
        return (
            f"The transition from {current_role} to {target_role} "
            "is a good option. Focus on the remaining required skills "
            "and build a practical project."
        )

    if len(skills_to_learn) <= 4:
        return (
            f"You can move from {current_role} to {target_role}, "
            "but you should first strengthen the required target-role skills."
        )

    return (
        f"The transition from {current_role} to {target_role} "
        "will require more preparation. Build the required skills "
        "step by step before applying for the target role."
    )


if __name__ == "__main__":
    show_dataset_info()
    trained_model = train_ml_model()

    test_transitions = [
        ("Game Developer", "Web Developer"),
        ("Game Developer", "Mobile Developer"),
        ("Frontend Developer", "Web Developer"),
        ("Backend Developer", "Full Stack Python Developer"),
        ("Data Analyst", "Data Scientist"),
        ("Data Scientist", "AIML")
    ]

    print("\nCAREER TRANSITION ANALYSIS")
    print("==========================")

    for current_role, target_role in test_transitions:
        result = analyze_transition(
            current_role,
            target_role,
            "Entry",
            "Bachelor's in Computer Science"
        )

        print("\n----------------------------------")
        print(f"{current_role} -> {target_role}")
        print("Common Skills:", result["common_skills"])
        print("Related Skills:", result["related_skills"])
        print("Skills Required:", result["skills_to_learn"])
        print("Skill Match:", result["skill_match"], "%")
        print("Role Match:", result["role_match"], "%")
        print("Experience Match:", result["experience_match"], "%")
        print("Education Match:", result["education_match"], "%")
        print("Transition Score:", result["transition_score"], "%")
        print("Difficulty:", result["difficulty"])
