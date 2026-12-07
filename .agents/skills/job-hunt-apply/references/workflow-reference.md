# Job Hunt & Apply Reference

## 1. `linkedin` MCP Tool Reference

| Tool | Purpose | Key Arguments |
| --- | --- | --- |
| `search_hiring_posts` | Search LinkedIn posts for hiring & email-to-apply leads | `keywords`, `date_posted` (`past_24_hours`, `past_week`, `past_month`), `sort_by` (`date`, `relevance`), `scroll_steps`, `max_results`, `hiring_only`, `email_only`, `include_hiring_terms`, `skills_filter` |
| `get_feed_posts` | Scan home feed for hiring posts & email leads | `keywords`, `skills_filter`, `scroll_steps`, `max_results`, `hiring_only`, `email_only` |
| `search_jobs` | Find matching LinkedIn job IDs | `keywords`, `location`, `max_pages` (1–10), `date_posted` (`past_hour`, `past_24_hours`, `past_week`, `past_month`), `job_type` (`full_time`, `part_time`, `contract`, `temporary`, `volunteer`, `internship`, `other`), `experience_level` (`internship`, `entry`, `associate`, `mid_senior`, `director`, `executive`), `work_type` (`on_site`, `remote`, `hybrid`), `easy_apply` (`true`/`false`), `sort_by` (`date`, `relevance`) |
| `get_job_details` | Full JD and metadata | `job_id` |
| `get_company_profile` | Company overview, posts, jobs | `company_name`, `sections` (`posts,jobs`) |
| `get_company_posts` | Recent company feed | `company_name` |
| `search_people` | Find recruiters / hiring managers | `keywords`, `location` |
| `get_person_profile` | Contact details & background | `linkedin_username`, `sections` (`experience,education,interests,honors,languages,contact_info,posts`) |
| `close_browser` | Free browser resources | none |

## 2. `playwright` MCP Application Checklist

Before clicking final Submit on LinkedIn Easy Apply or an external ATS:
1. Verify target company, role title, and location match the shortlisted job ID.
2. Verify attached resume filename and version (`job_hunt/resumes/...` or `job_hunt/tailored/...`).
3. Verify contact fields (email, phone, LinkedIn, GitHub) match `job_hunt/candidate_profile.md`.
4. Verify work authorization, sponsorship, notice period, and compensation fields are accurate.
5. Verify any open-ended screening answers are factual and reviewed by the user.
6. Pause and request explicit user approval before submitting.

## 3. Tracker Status Values

- `Saved` — discovered and logged, not yet evaluated
- `Shortlisted` — strong fit, preparing tailored resume/outreach
- `Ready` — materials ready, awaiting user confirmation or apply session
- `Applied` — submitted (record date + resume variant)
- `Referral Sent` — outreach sent to contact (record username)
- `Interviewing` — active interview stage
- `Closed` — rejected, withdrawn, or expired
