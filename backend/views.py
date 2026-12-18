from django.shortcuts import render, redirect, get_object_or_404
from apps.users.models import UserProfile, Job, Application
from pypdf import PdfReader

from career_ai.roadmap_ai import generate_ai_roadmap

def home(request):
    return render(request, "home.html")
def register_page(request):
    return render(request, "register.html")
def login_page(request):
    return render(request, "login.html")

def dashboard_page(request):

    if not request.user.is_authenticated:

        return redirect("/login/")

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    # Calculate Career Readiness Score

    score = 0

    if profile.target_role:
        score += 20

    if profile.experience_level:
        score += 20

    if profile.education:
        score += 20

    if profile.skills:
        score += 20

    if profile.bio:
        score += 20

    # Get total applications of the logged-in user

    application_count = Application.objects.filter(
        user=request.user
    ).count()

    # Get latest applications

    recent_applications = (
        Application.objects
        .filter(user=request.user)
        .select_related("job")
        .order_by("-applied_date")[:3]
    )

    # Get saved AI roadmap

    from career_ai.models import CareerRoadmap

    roadmap_stages = []

    try:

        saved_roadmap = CareerRoadmap.objects.get(
            user=request.user
        )

        roadmap_data = saved_roadmap.roadmap_data or {}

        # Show only first 4 stages on dashboard
        roadmap_stages = roadmap_data.get(
            "stages",
            []
        )[:4]

    except CareerRoadmap.DoesNotExist:

        roadmap_stages = []

    return render(
        request,
        "dashboard.html",
        {
            "user": request.user,
            "profile": profile,
            "readiness_score": score,
            "application_count": application_count,
            "recent_applications": recent_applications,
            "roadmap_stages": roadmap_stages,
        }
    )

def profile_page(request):

    if not request.user.is_authenticated:
        return redirect("/login/")

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":

        profile.target_role = request.POST.get("target_role", "")
        profile.experience_level = request.POST.get("experience_level", "")
        profile.education = request.POST.get("education", "")
        profile.skills = request.POST.get("skills", "")
        profile.bio = request.POST.get("bio", "")

        profile.save()

        return redirect("/profile/")

    return render(
        request,
        "profile.html",
        {
            "user": request.user,
            "profile": profile
        }
    )

def job_explorer_page(request):

    if not request.user.is_authenticated:
        return redirect("/login/")

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    search = request.GET.get("search", "").strip()
    location = request.GET.get("location", "").strip()

    jobs = Job.objects.all()

    if search:
        jobs = jobs.filter(
            title__icontains=search
        ) | jobs.filter(
            company__icontains=search
        ) | jobs.filter(
            skills__icontains=search
        )

    if location:
        jobs = jobs.filter(
            location__icontains=location
        )

    jobs = jobs.order_by("-created_at")

    # Calculate Job Match Percentage

    user_skills = [
        skill.strip().lower()
        for skill in profile.skills.split(",")
        if skill.strip()
    ]

    for job in jobs:
        job_skills = [
            skill.strip().lower()
            for skill in job.skills.split(",")
            if skill.strip()
    ]

        common_skills = set(user_skills) & set(job_skills)

        matched_skills = list(common_skills)
        missing_skills = list(set(job_skills) - set(user_skills))

        job.matched_skills = matched_skills
        job.missing_skills = missing_skills

        if job_skills:
            job.match_percentage = round(
                (len(common_skills) / len(job_skills)) * 100
            )
        else:
            job.match_percentage = 0

    return render(
        request,
        "job_explorer.html",
        {
            "jobs": jobs,
            "search": search,
            "location": location
        }
    )
def job_details_page(request, job_id):

    if not request.user.is_authenticated:
        return redirect("/login/")

    job = get_object_or_404(Job, id=job_id)

    return render(
        request,
        "job_details.html",
        {
            "job": job
        }
    )

def skill_gap_page(request):

    if not request.user.is_authenticated:
        return redirect("/login/")

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    # Get user's skills
    user_skills = [
        skill.strip().lower()
        for skill in profile.skills.split(",")
        if skill.strip()
    ]

    # Find the job matching the user's target role
    job = Job.objects.filter(
        title__iexact=profile.target_role
    ).first()

    matched_skills = []
    missing_skills = []
    skill_coverage = 0

    if job:

        # Get skills required by the job
        job_skills = [
            skill.strip().lower()
            for skill in job.skills.split(",")
            if skill.strip()
        ]

        # Skills the user has that the job requires
        matched_skills = [
            skill
            for skill in job_skills
            if skill in user_skills
        ]

        # Skills required by the job that user does not have
        missing_skills = [
            skill
            for skill in job_skills
            if skill not in user_skills
        ]

        # Calculate percentage
        if job_skills:
            skill_coverage = round(
                (len(matched_skills) / len(job_skills)) * 100
            )

    return render(
        request,
        "skill_gap.html",
        {
            "profile": profile,
            "user_skills": matched_skills,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "skill_coverage": skill_coverage,
        }
    )

def apply_job(request, job_id):

    if not request.user.is_authenticated:
        return redirect("/login/")

    job = get_object_or_404(Job, id=job_id)

    Application.objects.create(
        user=request.user,
        job=job
    )

    return redirect("/applications/")

def applications_page(request):

    if not request.user.is_authenticated:
        return redirect("/login/")

    applications = Application.objects.filter(
        user=request.user
    ).order_by("-applied_date")

    return render(
        request,
        "applications.html",
        {
            "applications": applications
        }
    )

def extract_resume_text(resume_file):

    reader = PdfReader(resume_file)

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text

def resume_page(request):

    if not request.user.is_authenticated:
        return redirect("/login/")

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    # -----------------------------------------
    # HANDLE RESUME UPLOAD
    # -----------------------------------------

    if request.method == "POST":

        uploaded_resume = request.FILES.get("resume")

        if uploaded_resume:

            profile.resume = uploaded_resume
            profile.save()
            return redirect("/resume/")

    # -----------------------------------------
    # PROFILE SKILLS
    # -----------------------------------------

    profile_skills = [
        skill.strip()
        for skill in profile.skills.split(",")
        if skill.strip()
    ]


    # -----------------------------------------
    # PROFILE SCORE
    # -----------------------------------------

    resume_score = 0

    role_complete = bool(profile.target_role)
    skills_complete = bool(profile.skills)
    education_complete = bool(profile.education)
    experience_complete = bool(profile.experience_level)
    bio_complete = bool(profile.bio)


    if profile.target_role:
        resume_score += 20

    if profile.skills:
        resume_score += 20

    if profile.education:
        resume_score += 20

    if profile.experience_level:
        resume_score += 20

    if profile.bio:
        resume_score += 20


    # -----------------------------------------
    # IMPROVEMENT MESSAGE
    # -----------------------------------------

    if not profile.target_role:

        improvement_message = (
            "Add your target role to improve your resume."
        )

    elif not profile.skills:

        improvement_message = (
            "Add your technical skills to strengthen your resume."
        )

    elif not profile.education:

        improvement_message = (
            "Add your education details to complete your resume."
        )

    elif not profile.experience_level:

        improvement_message = (
            "Add your experience level to improve your profile."
        )

    elif not profile.bio:

        improvement_message = (
            "Complete your About You section "
            "to strengthen your resume."
        )

    else:

        improvement_message = (
            "Your profile is complete. You can now focus "
            "on projects and measurable achievements."
        )


    return render(
        request,
        "resume.html",
        {
            "user": request.user,
            "profile": profile,
            "resume_score": resume_score,
            "profile_skills": profile_skills,
            "role_complete": role_complete,
            "skills_complete": skills_complete,
            "education_complete": education_complete,
            "experience_complete": experience_complete,
            "bio_complete": bio_complete,
            "improvement_message": improvement_message,
        }
    )

def remove_resume(request):

    if not request.user.is_authenticated:
        return redirect("/login/")

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if profile.resume:

        profile.resume.delete(save=False)

        profile.resume = None

        profile.save()

    return redirect("/resume/")


def resume_analyzer_page(request):

    if not request.user.is_authenticated:
        return redirect("/login/")

    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    analysis = {}

    if profile.resume:

        resume_text = extract_resume_text(profile.resume)

        resume_text_lower = resume_text.lower()

        # -----------------------------
        # Target Role
        # -----------------------------

        target_role = profile.target_role.strip()

        # -----------------------------
        # Role Requirements
        # -----------------------------

        role_requirements = {

            "python developer": [
                "python",
                "django",
                "rest api",
                "sql",
                "git"
            ],

            "backend developer": [
                "python",
                "django",
                "rest api",
                "sql",
                "git"
            ],

            "frontend developer": [
                "html",
                "css",
                "javascript",
                "react",
                "git"
            ],

            "full stack developer": [
                "html",
                "css",
                "javascript",
                "react",
                "python",
                "django",
                "sql",
                "git"
            ],

            "software developer": [
                "python",
                "java",
                "sql",
                "git",
                "data structures"
            ],

            "data analyst": [
                "python",
                "sql",
                "excel",
                "power bi",
                "statistics"
            ]
        }

        required_skills = role_requirements.get(
            target_role.lower(),
            []
        )

        # -----------------------------
        # Skill Matching
        # -----------------------------

        matched_skills = []
        missing_skills = []

        for skill in required_skills:

            if skill.lower() in resume_text_lower:
                matched_skills.append(skill)

            else:
                missing_skills.append(skill)

        if required_skills:

            role_match = round(
                (len(matched_skills) / len(required_skills)) * 100
            )

        else:

            role_match = 0

        # -----------------------------
        # Resume Sections
        # -----------------------------

        section_keywords = {

            "Summary": [
                "summary",
                "profile",
                "objective"
            ],

            "Skills": [
                "skills",
                "technical skills"
            ],

            "Experience": [
                "experience",
                "work experience",
                "employment"
            ],

            "Education": [
                "education",
                "academic"
            ],

            "Projects": [
                "projects",
                "project"
            ],

            "Certifications": [
                "certifications",
                "certification"
            ]
        }

        sections = []

        for section, keywords in section_keywords.items():

            for keyword in keywords:

                if keyword in resume_text_lower:

                    sections.append(section)
                    break

        # -----------------------------
        # Resume Quality
        # -----------------------------

        structure_score = 0

        if "Summary" in sections:
            structure_score += 20

        if "Skills" in sections:
            structure_score += 20

        if "Experience" in sections:
            structure_score += 20

        if "Education" in sections:
            structure_score += 20

        if "Projects" in sections:
            structure_score += 10

        if "Certifications" in sections:
            structure_score += 10

        # -----------------------------
        # Skill Score
        # -----------------------------

        if required_skills:

            skills_score = role_match

        else:

            skills_score = 0

        # -----------------------------
        # Experience Score
        # -----------------------------

        experience_score = 20 if "Experience" in sections else 0

        # -----------------------------
        # Education Score
        # -----------------------------

        education_score = 20 if "Education" in sections else 0

        # -----------------------------
        # Resume Quality
        # -----------------------------

        resume_quality = round(
            (
                structure_score +
                skills_score +
                experience_score +
                education_score
            ) / 3
        )

        # -----------------------------
        # Role Status
        # -----------------------------

        if role_match >= 70:

            role_status = "Strong Alignment"

            role_message = (
                "Your resume contains most of the skills "
                "expected for your target role."
            )

        elif role_match >= 40:

            role_status = "Partial Alignment"

            role_message = (
                "Your resume has some relevant skills, "
                "but several important skills are missing."
            )

        else:

            role_status = "Low Alignment"

            role_message = (
                "Your resume currently has limited alignment "
                "with your selected target role."
            )

        # -----------------------------
        # Quality Status
        # -----------------------------

        if resume_quality >= 75:

            quality_status = "Good Resume Structure"

        elif resume_quality >= 50:

            quality_status = "Needs Improvement"

        else:

            quality_status = "Incomplete Resume"

        # -----------------------------
        # Recommendations
        # -----------------------------

        recommendations = []

        if missing_skills:

            recommendations.append({
                "icon": "🛠️",
                "title": "Develop Missing Skills",
                "description": (
                    "Focus on: " +
                    ", ".join(missing_skills)
                )
            })

        if "Projects" not in sections:

            recommendations.append({
                "icon": "💻",
                "title": "Add Projects",
                "description": (
                    "Add relevant projects that demonstrate "
                    "your practical skills."
                )
            })

        if "Summary" not in sections:

            recommendations.append({
                "icon": "📝",
                "title": "Add a Professional Summary",
                "description": (
                    "Add a short summary focused on your "
                    "target career role."
                )
            })

        if role_match < 50:

            recommendations.append({
                "icon": "🎯",
                "title": "Improve Role Alignment",
                "description": (
                    "Customize your resume around the skills "
                    "and experience required for your target role."
                )
            })

        if not recommendations:

            recommendations.append({
                "icon": "🚀",
                "title": "Keep Strengthening Your Profile",
                "description": (
                    "Your resume has a good foundation. "
                    "Focus on measurable achievements and strong projects."
                )
            })

        # -----------------------------
        # Final Analysis
        # -----------------------------

        analysis = {

            "role_match": role_match,

            "role_status": role_status,

            "role_message": role_message,

            "resume_quality": resume_quality,

            "quality_status": quality_status,

            "quality_message": (
                "Your resume has been analyzed using "
                "its detected sections and target-role skills."
            ),

            "matched_skills": matched_skills,

            "missing_skills": missing_skills,

            "structure_score": structure_score,

            "skills_score": skills_score,

            "experience_score": experience_score,

            "education_score": education_score,

            "sections": sections,

            "recommendations": recommendations
        }

    return render(
        request,
        "resume_analyzer.html",
        {
            "user": request.user,
            "profile": profile,
            "analysis": analysis,
        }
    )

def settings_page(request):
    return render(request, "settings.html")