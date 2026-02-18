from bs4 import BeautifulSoup
from src.models.profile import LinkedInProfile, Experience, Certification, Project
from src.utils.logger import logger

class ProfileParser:
    @staticmethod
    def _get_text(element, selector, default=None):
        if not element:
            return default
        found = element.select_one(selector)
        if found:
            return found.get_text(separator=" ", strip=True).replace("... see more", "").strip()
        return default

    @classmethod
    def parse_html(cls, html_content, url):
        soup = BeautifulSoup(html_content, 'html.parser')

        full_name = cls._get_text(soup, 'h1.top-card-layout__title', "Unknown")

        location = cls._get_text(soup, '.profile-info-subheader span:first-child') or \
                   cls._get_text(soup, '.top-card__subline-item')

        about_container = soup.select_one('section.summary .core-section-container__content')
        about = None

        if about_container:
            import copy
            clean_about = copy.copy(about_container)

            for noise in clean_about.select('.sign-in-modal, button, script, style'):
                noise.decompose()

            about = clean_about.get_text(strip=True).replace("... see more", "")

        experiences = []
        exp_items = soup.select('.experience .experience-item, .experience-group__contents .experience-item')
        for item in exp_items:
            title = cls._get_text(item, '.experience-item__title')
            if title:
                experiences.append(Experience(
                    title=title,
                    company=cls._get_text(item, '.experience-item__subtitle') or "N/A",
                    duration=cls._get_text(item, '.experience-item__duration'),
                    location=cls._get_text(item, '.experience-item__location'),
                    description=cls._get_text(item, '.show-more-less-text')
                ))

        certifications = []

        cert_items = soup.select('section.certifications li.profile-section-card')
        for item in cert_items:
            name = cls._get_text(item, 'h3')
            if name:
                cred_id_elem = item.find(lambda e: e.name == "div" and "Credential ID" in e.text)
                cred_id = None
                if cred_id_elem:
                    cred_id = cred_id_elem.get_text(strip=True).replace("Credential ID", "").strip()

                certifications.append(Certification(
                    name=name,
                    issuer=cls._get_text(item, 'h4'),
                    issue_date=cls._get_text(item, 'time'),
                    credential_id=cred_id
                ))

        projects = []

        project_items = soup.select('section.projects li.personal-project')
        for item in project_items:
            title = cls._get_text(item, 'h3')
            if title:
                projects.append(Project(
                    title=title,
                    description=cls._get_text(item, '.show-more-less-text__text--less'),
                    duration=cls._get_text(item, '.date-range')
                ))

        logger.debug(f"Successfully parsed profile: {full_name}")

        return LinkedInProfile(
            full_name=full_name,
            location=location,
            about=about,
            experiences=experiences,
            certifications=certifications,
            projects=projects,
            profile_url=url
        )