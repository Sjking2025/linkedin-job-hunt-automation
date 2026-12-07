# LinkedIn MCP Server — Full Codebase Analysis

## 📐 Architecture Overview

The codebase follows **Hexagonal Architecture (Ports & Adapters)** cleanly organized into 5 distinct layers:

```
linkedin_mcp_server/
├── domain/          ← Core: models, parsers, exceptions, value objects (no dependencies)
├── ports/           ← Abstract interfaces (BrowserPort, AuthPort, ConfigPort)
├── application/     ← Use cases (orchestration only, no framework coupling)
├── adapters/
│   ├── driven/      ← Infrastructure adapters (browser, auth, config)
│   └── driving/     ← Entry points (CLI, MCP tools)
└── container.py     ← Composition root (DI wiring)
```

```mermaid
flowchart TD
    CLI["CLI (cli.py)"] --> Container
    Container --> UCPerson["ScrapePersonUseCase"]
    Container --> UCCompany["ScrapeCompanyUseCase"]
    Container --> UCJob["ScrapeJobUseCase"]
    Container --> UCSearchPeople["SearchPeopleUseCase"]
    Container --> UCSearchJobs["SearchJobsUseCase"]
    Container --> UCSession["ManageSessionUseCase"]
    UCPerson --> BrowserPort
    UCPerson --> AuthPort
    BrowserPort --> PatchrightAdapter["PatchrightBrowserAdapter"]
    AuthPort --> ProfileAuthAdapter
    Container --> MCPTools["MCP Tools (person/company/job/session)"]
    MCPTools --> UCPerson & UCJob & UCSearchPeople & UCSearchJobs
```

---

## 📁 File-by-File Analysis

### 🔵 Domain Layer ([domain/](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/error_mapping.py#26-82))

#### [exceptions.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/exceptions.py)
- Clean exception hierarchy rooted at [LinkedInMCPError](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/exceptions.py#8-10)
- 8 exception classes covering: Auth, Rate Limiting, Scraping, Network, Config
- [RateLimitError](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/exceptions.py#30-36) carries a `suggested_wait_time` — good for actionable UX
- ✅ No external dependencies

#### [value_objects.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/value_objects.py)
- 4 frozen `@dataclass` objects: [SectionConfig](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/value_objects.py#7-14), [PageContent](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/value_objects.py#16-23), [BrowserConfig](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/value_objects.py#25-37), [AppConfig](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/value_objects.py#54-61)
- Immutable config objects passed cleanly through layers
- ✅ All primitives, no external dependencies

#### [models/person.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py)
- 14 dataclass models covering: [PersonMainProfile](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#6-18), `ExperienceEntry/Section`, `EducationEntry/Section`, [ContactInfo](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#59-69), `InterestEntry/Section`, `HonorEntry/Section`, `LanguageEntry/Section`, `PersonPostEntry/Section`, `RecommendationEntry/Section`, [GenericSection](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#163-169)
- All fields typed as `str | None = None` — defensive and nullable
- ⚠️ [RecommendationsSection](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#154-161), [InterestsSection](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#82-88) etc. are defined in [person.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py) but **not exported** in [domain/models/__init__.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/__init__.py) — minor gap

#### [models/company.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/company.py) · [models/job.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/job.py) · [models/search.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/search.py) · [models/responses.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/responses.py)
- Company models: `CompanyAbout`, `CompanyPostEntry/Section`, `CompanyJobEntry/Section`
- Job model: `JobPostingDetail` with structured fields
- Search models: `PersonSearchResult`, `PeopleSearchResults`, `JobSearchResultEntry`, `JobSearchResults`
- Response wrappers: `ScrapeResponse`, `SessionStatus`, `JobSearchResponse`

#### [parsers/__init__.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/__init__.py)
- **Section registries** (`PERSON_SECTIONS`, `COMPANY_SECTIONS`) map section names → [SectionConfig](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/value_objects.py#7-14) objects
- **Parser registries** (`_PERSON_PARSERS`, `_COMPANY_PARSERS`, `_SEARCH_PARSERS`) map section names → parser functions
- [parse_section()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/__init__.py#124-154) acts as a routing hub — dispatches to the right parser by `entity_type` + `section_name`
- [parse_person_sections()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/__init__.py#178-181) and [parse_company_sections()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/__init__.py#183-186) validate user-supplied comma-separated section strings
- ✅ Very clean routing pattern — easy to extend

#### [parsers/person.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/person.py) (32 KB — largest file)
- BeautifulSoup-based HTML parsers for all person sections
- Functions: `parse_person_main_profile`, `parse_experience`, `parse_education`, `parse_interests`, `parse_honors`, `parse_languages`, `parse_person_posts`, `parse_recommendations`, `parse_contact_info`, `parse_generic`
- ⚠️ Largest and most fragile file — LinkedIn HTML structure changes will break parsers here first

#### [parsers/company.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/company.py) · [parsers/job.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/job.py) · [parsers/search.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/search.py) · [parsers/common.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/common.py)
- Analogous parsing functions for company, job, and search results
- [common.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/common.py) holds shared HTML utilities (text cleaning, etc.)

---

### 🟢 Ports Layer (`ports/`)

#### [browser.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/browser.py)
- [BrowserPort](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/browser.py#9-75) ABC with 10 abstract methods:
  [navigate](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#132-156), [extract_page_html](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/browser.py#17-25), [extract_overlay_html](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#176-197), [extract_search_page_html](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/browser.py#31-35), [extract_job_ids](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#217-243), [get_total_search_pages](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#244-264), [get_current_url](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/browser.py#46-50), [get_cookies](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/browser.py#51-60), [add_cookies](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#284-291), [is_alive](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/browser.py#66-70), [close](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/browser.py#71-75)
- ✅ Well-defined, testable contract

#### [auth.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/auth.py)
- [AuthPort](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/auth.py#7-52) ABC with 7 abstract methods:
  [is_authenticated](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/auth.py#10-14), [ensure_authenticated](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py#124-130), [has_credentials](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/auth.py#20-24), [login_interactive](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py#143-194), [export_cookies](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/auth.py#33-37), [import_cookies](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py#228-258), [clear_credentials](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py#259-272), [get_profile_path](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py#273-276)
- ✅ Covers authentication lifecycle fully

#### [config.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/config.py)
- `ConfigPort` ABC with single [load() -> AppConfig](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/env_config.py#29-99) method
- ✅ Minimal, focused interface

---

### 🟡 Application Layer (`application/`)

#### [scrape_base.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/scrape_base.py)
- [scrape_sections()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/scrape_base.py#24-122) — **shared orchestration function** used by [ScrapePersonUseCase](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/scrape_person.py#13-40) and `ScrapeCompanyUseCase`
- Flow: authenticate → iterate sections → navigate → extract HTML → parse → accumulate
- 2-second `NAV_DELAY` between section navigations (anti-detection)
- Critical/network errors propagate; individual section failures are recorded in `failed_sections` map — **partial success pattern**
- ✅ Excellent DRY design

#### [scrape_person.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/scrape_person.py) · [scrape_company.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/scrape_company.py)
- Thin wrappers that call [scrape_sections()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/scrape_base.py#24-122) with entity-specific configs
- ✅ Minimal — ~40 lines each

#### [scrape_job.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/scrape_job.py)
- Fetches a single job posting by [job_id](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#217-243)
- URL pattern: `https://www.linkedin.com/jobs/view/{job_id}/`

#### [search_jobs.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/search_jobs.py) (5.5 KB)
- Most complex use case — builds LinkedIn job search URLs with extensive filter parameters (date, type, experience level, work type, easy apply, sort)
- Multi-page pagination loop (up to 10 pages)
- Extracts job IDs with [extract_job_ids()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#217-243) from browser

#### [search_people.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/search_people.py)
- Simpler search: constructs LinkedIn people search URL with keywords + location
- Returns `PeopleSearchResults`

#### [manage_session.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/manage_session.py)
- Handles [login](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/manage_session.py#41-49), [logout](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/manage_session.py#50-57), [check_status](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/manage_session.py#20-40), [close_browser](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/manage_session.py#15-19), [export_cookies](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/auth.py#33-37), [import_cookies](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py#228-258)
- All return `SessionStatus` value objects
- ✅ Good separation of session lifecycle from scraping

---

### 🔴 Adapters — Driven (`adapters/driven/`)

#### [patchright_browser.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py) (415 lines)
- Implements [BrowserPort](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/browser.py#9-75) using **Patchright** (Playwright fork that bypasses bot detection)
- **Lazy initialization** — browser starts only on first use ([_ensure_browser()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#88-129))
- **Persistent browser context** — reuses Chrome user data directory for session persistence
- **User agent rotation** — picks randomly from a pool of 6 realistic Chrome UAs
- Anti-bot measures: disables `AutomationControlled`, persistent profile, no-sandbox
- Rate limit detection via page body text scan
- Auth redirect detection on every navigation
- Modal/cookie banner dismissal (best-effort)
- Lazy scroll to load dynamic content
- Job sidebar scroll (separate from main scroll)
- 3-attempt retry on navigation failure with exponential backoff
- ⚠️ Single [Page](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/value_objects.py#16-23) instance — no tab/concurrency handling (serial scraping only)
- ⚠️ No page load timeout override in [extract_overlay_html](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#176-197) — potential hang

#### [profile_auth.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py) (397 lines)
- Implements [AuthPort](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/ports/auth.py#7-52) using persistent browser profile
- **3-layer auth check**: Cache (2-min TTL) → Cookie check (`li_at`) → Full navigation check
- Cookie expiry validation (timestamp-based)
- **Warm-up strategy** — visits 5–7 random popular sites before login to build realistic browsing fingerprint
- Cookie import/export to `cookies.json` with file permissions `0o600`
- [_sanitize_cookies_for_import()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py#369-397) strips incompatible fields for Playwright
- [_poll_for_login()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py#348-368) uses monotonic clock for accurate 5-minute login timeout polling
- ✅ Most sophisticated file in the codebase

#### [env_config.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/env_config.py)
- Implements `ConfigPort` — loads config with precedence: CLI > `.env.local` > `.env` > defaults
- All env vars prefixed `LINKEDIN_*`
- Safe int/bool parsers with fallback to defaults

---

### 🟠 Adapters — Driving (`adapters/driving/`)

#### [cli.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/cli.py)
- Main entry point — builds `argparse` parser, loads config, wires container, dispatches CLI commands
- Supports: `--login`, `--logout`, `--status`, `--headless/--no-headless`, `--transport`, `--log-level`
- Correctly uses `dataclasses.replace()` to create non-headless config for `--login`

#### [mcp_server.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_server.py)
- [create_mcp_server()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_server.py#18-40) creates `FastMCP` instance, registers all tool groups
- Uses `@asynccontextmanager` for lifecycle — closes browser on shutdown
- ✅ Clean factory pattern

#### [error_mapping.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/error_mapping.py)
- Single function [map_domain_error()](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/error_mapping.py#26-82) — maps all domain exceptions → `ToolError` with user-friendly messages
- **Only file** that imports `fastmcp.exceptions` — keeps domain exception handling isolated
- ✅ Clean anti-corruption layer

#### [serialization.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/serialization.py)
- `serialize_scrape_response()` and `serialize_sections()` convert domain dataclasses → plain dicts for JSON serialization
- Uses `dataclasses.asdict()` with filtering of `None` values

#### [mcp_tools/person.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/person.py)
- Registers [get_person_profile](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/person.py#22-45) and [search_people](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/container.py#66-69) MCP tools
- ✅ Thin adapter — all logic delegated to use cases

#### [mcp_tools/company.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/company.py)
- Registers `get_company_profile` MCP tool

#### [mcp_tools/job.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/job.py)
- Registers [get_job_details](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/job.py#23-40) and [search_jobs](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/container.py#70-73) MCP tools
- [search_jobs](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/container.py#70-73) exposes all 8 filter parameters to MCP clients

#### [mcp_tools/session.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/session.py)
- Registers session management tools ([login](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/manage_session.py#41-49), [logout](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/manage_session.py#50-57), [status](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/manage_session.py#20-40), [close_browser](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/manage_session.py#15-19), etc.)

---

### 🔷 Composition Root

#### [container.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/container.py)
- **Single source of truth** for all wiring
- Instantiates [PatchrightBrowserAdapter](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#78-415) → [ProfileAuthAdapter](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py#73-397) → 6 use cases
- All use cases expose typed properties
- ✅ Only file that imports concrete adapter classes (as intended)

---

## 📊 Codebase Metrics

| Metric | Value |
|---|---|
| Total Python files | ~35 |
| Largest file | [parsers/person.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/person.py) — 32 KB, ~900 lines |
| Second largest | [patchright_browser.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py) + [profile_auth.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/profile_auth.py) — ~415 lines each |
| Architecture | Hexagonal (Ports & Adapters) |
| Transport options | `stdio` (default), `streamable-http` |
| Python version required | ≥ 3.12 |
| Key dependencies | `patchright`, `fastmcp`, `beautifulsoup4`, `lxml`, `python-dotenv` |
| MCP tools exposed | 8 ([get_person_profile](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/person.py#22-45), [search_people](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/container.py#66-69), `get_company_profile`, `get_company_posts`, [get_job_details](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/job.py#23-40), [search_jobs](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/container.py#70-73), + session tools) |

---

## ✅ Strengths

1. **Clean Hexagonal Architecture** — domain has zero external imports; adapters are swappable
2. **Partial success pattern** — individual section failures don't abort the whole scrape
3. **Layered auth checking** (cache → cookie → navigation) minimizes network calls
4. **Anti-detection measures** — agent disguise via UA rotation, persistent profiles, `AutomationControlled` disabled, warm-up browsing
5. **Single composition root** ([container.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/container.py)) — all wiring in one place
6. **Error isolation** — domain exceptions never leak to MCP; [error_mapping.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/error_mapping.py) is the only boundary
7. **Immutable value objects** — frozen dataclasses for all config and content
8. **Monotonic clock usage** in auth polling — immune to system clock changes
9. **Cookie portability** — export/import via `cookies.json` with secure file permissions
10. **Well-documented** — every file has a descriptive module docstring

---

## ⚠️ Issues & Improvement Suggestions

### High Priority
| Issue | Location | Suggestion |
|---|---|---|
| **[mcp_config.json](file:///c:/Users/sanja/.gemini/antigravity/mcp_config.json) path bug** | [mcp_config.json](file:///c:/Users/sanja/.gemini/antigravity/mcp_config.json) | `D:linkedin-mcp-server` → `D:\\linkedin-mcp-server` (**already fixed**) |
| **Parser fragility** | [parsers/person.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/parsers/person.py) | LinkedIn HTML changes will silently break parsing; add HTML structure version detection or integration tests |
| **Single browser page** | [patchright_browser.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py) | Serial scraping only; concurrent requests would need multiple page contexts |

### Medium Priority
| Issue | Location | Suggestion |
|---|---|---|
| **Missing [__init__.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/__init__.py) exports** | [domain/models/__init__.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/__init__.py) | [RecommendationsSection](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#154-161), [InterestsSection](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#82-88), [HonorsSection](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#99-105), [LanguagesSection](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#115-121), [PersonPostsSection](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#134-140), [PersonPostEntry](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py#123-132) are in [person.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/domain/models/person.py) but not exported |
| **No `.env.example`** | Project root | No template for environment variables — developers must read [env_config.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/env_config.py) to understand config options |
| **No tests for parsers** | `tests/` | Parsers are the most brittle code; snapshot-based HTML parsing tests would help catch breakage early |
| **[extract_overlay_html](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py#176-197) timeout** | `patchright_browser.py:186` | Uses `self._config.default_timeout` for dialog wait, but no exception handling guarantees clean exit |

### Low Priority
| Issue | Location | Suggestion |
|---|---|---|
| **`type` statement requires Python 3.12** | `parsers/__init__.py:76` | The `type ParsedSection = ...` syntax is Python 3.12+ only — document this constraint clearly |
| **No retry in scrape_base** | [scrape_base.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/application/scrape_base.py) | Navigation retries are in [patchright_browser.py](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driven/patchright_browser.py), but parsing errors only get logged — no retry |
| **`_WARM_UP_POOL` hardcoded** | `profile_auth.py:48` | Login warm-up pool could be configurable via env var |

---

## 🔌 Exposed MCP Tools Summary

| Tool | Description |
|---|---|
| [get_person_profile](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/person.py#22-45) | Scrape LinkedIn person profile with optional extra sections |
| [search_people](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/container.py#66-69) | Search LinkedIn people by keywords and optional location |
| `get_company_profile` | Scrape LinkedIn company profile with optional sections |
| `get_company_posts` | Scrape company posts feed |
| [get_job_details](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/job.py#23-40) | Get full details for a job posting by ID |
| [search_jobs](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/container.py#70-73) | Search jobs with 8 filter parameters, returns job IDs |

---

## 🔄 Request Flow (Example: [get_person_profile](file:///d:/linkedin-mcp-server/src/linkedin_mcp_server/adapters/driving/mcp_tools/person.py#22-45))

```
MCP Client
  → mcp_tools/person.py :: get_person_profile()
  → ScrapePersonUseCase.execute(username, sections)
  → scrape_sections() in scrape_base.py
    → auth.ensure_authenticated()
    → browser.extract_page_html(url)  ← PatchrightBrowserAdapter
    → parse_section(section_name, html)  ← domain parsers
  → serialize_scrape_response(result)
  → JSON dict returned to MCP client
  Error path → map_domain_error() → ToolError
```
