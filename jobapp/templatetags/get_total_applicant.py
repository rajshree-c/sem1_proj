from django import template

register = template.Library()


@register.simple_tag(name='get_total_applicant')
def get_total_applicant(total_applicants, job):

    # If total_applicants is not a dictionary, return 0 safely
    if not isinstance(total_applicants, dict):
        return 0

    # Safely get count, default to 0 if job.id not found
    return total_applicants.get(job.id, 0)


        

