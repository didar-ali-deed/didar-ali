
"use client";

import {
  FormEvent,
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";
import Image from "next/image";
import {
  ArrowDownRight,
  ArrowUpRight,
  BarChart3,
  BrainCircuit,
  Check,
  CheckCircle2,
  ChevronRight,
  Code2,
  Database,
  Download,
  Github,
  GraduationCap,
  Linkedin,
  Mail,
  MapPin,
  Menu,
  Moon,
  Phone,
  Send,
  Sun,
  Wrench,
  X,
} from "lucide-react";

import {
  certifications,
  education,
  experience,
  navItems,
  profile,
  projects,
  publication,
  skillGroups,
  type Discipline,
  type Project,
} from "@/data";

const skillIcons = {
  code: Code2,
  brain: BrainCircuit,
  chart: BarChart3,
  tool: Wrench,
  database: Database,
};

const projectFilters = [
  "All work",
  "Data Analysis",
  "AI/ML Engineering",
  "Python Development",
] as const;

type ProjectFilter = (typeof projectFilters)[number];

type ContactStatus = "idle" | "sending" | "sent" | "error";

/* -------------------------------------------------------------------------- */
/* Section Introduction                                                       */
/* -------------------------------------------------------------------------- */

function SectionIntro({
  index,
  eyebrow,
  title,
  copy,
}: {
  index?: string;
  eyebrow: string;
  title: string;
  copy: string;
}) {
  return (
    <div className="section-intro">
      <div>
        <p className="eyebrow">
          {index && <span>{index}</span>}
          {eyebrow}
        </p>
        <h2>{title}</h2>
      </div>

      <p className="section-copy">{copy}</p>
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* Theme Toggle                                                               */
/* -------------------------------------------------------------------------- */

function ThemeToggle() {
  const [light, setLight] = useState(false);

  useEffect(() => {
    setLight(
      document.documentElement.classList.contains("light")
    );
  }, []);

  const toggle = () => {
    const next = !light;
    const root = document.documentElement;

    setLight(next);

    root.classList.remove("dark");
    root.classList.toggle("light", next);

    root.style.colorScheme = next ? "light" : "dark";

    try {
      localStorage.setItem(
        "theme",
        next ? "light" : "dark"
      );
    } catch {
      // Theme switching still works without localStorage.
    }
  };

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label={`Switch to ${light ? "dark" : "light"} mode`}
      className="icon-button"
    >
      {light ? <Moon size={18} /> : <Sun size={18} />}
    </button>
  );
}

/* -------------------------------------------------------------------------- */
/* Header                                                                     */
/* -------------------------------------------------------------------------- */

function Header() {
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState("about");

  useEffect(() => {
    let frame = 0;

    const update = () => {
      const current = [...navItems]
        .reverse()
        .find(
          ({ href }) =>
            (document
              .querySelector(href)
              ?.getBoundingClientRect().top ?? Infinity) <= 150
        );

      setActive(current?.href.slice(1) ?? "about");
    };

    const onScroll = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(update);
    };

    update();

    window.addEventListener("scroll", onScroll, {
      passive: true,
    });

    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", onScroll);
    };
  }, []);

  useEffect(() => {
    const close = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setOpen(false);
      }
    };

    window.addEventListener("keydown", close);

    return () => {
      window.removeEventListener("keydown", close);
    };
  }, []);

  return (
    <header className="site-header">
      <div className="container header-content">
        <a
          href="#about"
          className="brand"
          aria-label="Didar Ali - introduction"
        >
          <span className="brand-mark">DA</span>
          <span>Didar Ali</span>
        </a>

        <nav
          className="desktop-nav"
          aria-label="Main navigation"
        >
          {navItems.map((item) => (
            <a
              key={item.href}
              href={item.href}
              aria-current={
                active === item.href.slice(1)
                  ? "location"
                  : undefined
              }
              className="nav-link"
            >
              {item.label}
            </a>
          ))}
        </nav>

        <div className="header-actions">
          <a href="#contact" className="header-cta">
            Let's talk <ArrowUpRight size={14} />
          </a>

          <ThemeToggle />

          <button
            type="button"
            onClick={() => setOpen(!open)}
            aria-label={
              open ? "Close navigation" : "Open navigation"
            }
            aria-expanded={open}
            aria-controls="mobile-navigation"
            className="icon-button menu-toggle"
          >
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </div>

      {open && (
        <nav
          id="mobile-navigation"
          className="mobile-menu"
          aria-label="Mobile navigation"
        >
          <div className="container">
            {navItems.map((item) => (
              <a
                onClick={() => setOpen(false)}
                key={item.href}
                href={item.href}
                className="mobile-link"
                aria-current={
                  active === item.href.slice(1)
                    ? "location"
                    : undefined
                }
              >
                {item.label}
                <ArrowUpRight size={15} />
              </a>
            ))}
          </div>
        </nav>
      )}
    </header>
  );
}

/* -------------------------------------------------------------------------- */
/* Project Links                                                              */
/* -------------------------------------------------------------------------- */

function ProjectLinks({
  project,
}: {
  project: Project;
}) {
  if (!project.repository && !project.demo) {
    return null;
  }

  return (
    <div className="project-links">
      {project.repository && (
        <a
          href={project.repository}
          target="_blank"
          rel="noreferrer"
          className="project-link"
          aria-label={`${project.title} repository (opens in a new tab)`}
        >
          <Github size={15} />
          Code <ArrowUpRight size={13} />
        </a>
      )}

      {project.demo && (
        <a
          href={project.demo}
          title={project.demoNote}
          target="_blank"
          rel="noreferrer"
          className="project-link"
          aria-label={`${project.title} live demo (opens in a new tab)`}
        >
          Live demo <ArrowUpRight size={13} />
        </a>
      )}
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* Project Cover                                                              */
/* -------------------------------------------------------------------------- */

function ProjectCover({
  project,
  large = false,
}: {
  project: Project;
  large?: boolean;
}) {
  return (
    <div className="project-cover">
      {project.image ? (
        <Image
          src={project.image}
          alt={`${project.title} - ${project.imageLabel || "project preview"
            }`}
          fill
          sizes={
            large
              ? "(max-width: 640px) 90vw, 900px"
              : "(max-width: 639px) 92vw, (max-width: 1023px) 45vw, 370px"
          }
          className="object-contain"
        />
      ) : (
        <Code2 size={44} aria-hidden="true" />
      )}
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* Project Modal                                                              */
/* -------------------------------------------------------------------------- */

function ProjectModal({
  project,
  onClose,
}: {
  project: Project;
  onClose: () => void;
}) {
  const dialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    const previousFocus =
      document.activeElement as HTMLElement | null;

    const previousOverflow = document.body.style.overflow;

    dialog?.showModal();
    document.body.style.overflow = "hidden";

    return () => {
      dialog?.close();
      document.body.style.overflow = previousOverflow;

      previousFocus?.focus({
        preventScroll: true,
      });
    };
  }, []);

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="project-dialog-title"
      aria-describedby="project-dialog-description"
      aria-modal="true"
      className="project-dialog"
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
      onClick={(event) => {
        if (event.target === event.currentTarget) {
          onClose();
        }
      }}
    >
      <div className="modal-panel">
        <button
          type="button"
          onClick={onClose}
          aria-label="Close project details"
          className="icon-button modal-close"
          autoFocus
        >
          <X size={20} />
        </button>

        <p className="eyebrow modal-eyebrow">
          {project.type}
        </p>

        <h2 id="project-dialog-title">
          {project.title}
        </h2>

        <p
          id="project-dialog-description"
          className="section-copy"
        >
          {project.description}
        </p>

        <div className="modal-media">
          <ProjectCover project={project} large />
        </div>

        {project.image && (
          <a
            className="text-link image-link"
            href={project.image}
            target="_blank"
            rel="noreferrer"
          >
            View full-size image <ArrowUpRight size={14} />
          </a>
        )}

        {project.metrics && (
          <div className="project-metrics">
            {project.metrics.map((metric) => (
              <p key={metric}>{metric}</p>
            ))}
          </div>
        )}

        <div className="modal-details">
          <h3>What I Built</h3>

          <ul>
            {project.bullets.map((bullet) => (
              <li key={bullet}>
                <CheckCircle2 size={17} />
                {bullet}
              </li>
            ))}
          </ul>
        </div>

        <div className="tag-list">
          {project.tags.map((tag) => (
            <span key={tag} className="tag">
              {tag}
            </span>
          ))}
        </div>

        <div className="modal-links">
          <ProjectLinks project={project} />

          {project.demoNote && (
            <p className="demo-note">
              {project.demoNote}
            </p>
          )}
        </div>
      </div>
    </dialog>
  );
}

/* -------------------------------------------------------------------------- */
/* Hero                                                                       */
/* -------------------------------------------------------------------------- */

function Hero() {
  return (
    <section id="about" className="hero-section">
      <div className="container">
        <div className="hero-layout">
          <div>
            <p className="hero-kicker">
              <span className="status-dot" />
              {profile.availability}
            </p>

            <p className="hero-identification">
              {profile.roleLine}
            </p>

            <h1 className="hero-title">
              {profile.name}
            </h1>

            <p className="hero-summary">
              I build with data, machine learning models, and
              Python. {profile.summary}
            </p>

            <div className="hero-actions">
              <a
                href="#projects"
                className="button button-primary"
              >
                Explore Projects <ArrowDownRight size={17} />
              </a>

              <a
                href="#contact"
                className="button button-secondary"
              >
                Contact Me <ArrowUpRight size={17} />
              </a>
            </div>

            <div
              className="resume-links"
              aria-label="Download a CV"
            >
              {profile.resumes.map((resume) => (
                <a
                  key={resume.href}
                  href={resume.href}
                  download
                  className="text-link"
                >
                  {resume.label} <Download size={14} />
                </a>
              ))}
            </div>

            <div className="hero-meta">
              <span>
                <MapPin size={15} />
                {profile.location}
              </span>

              <span>Open to relocation</span>
            </div>
          </div>

          <figure className="portrait-card">
            <div className="portrait-image">
              <Image
                src={profile.photo}
                alt="Portrait of Didar Ali"
                fill
                sizes="(max-width: 899px) 340px, 360px"
                priority
                className="portrait-photo"
              />
            </div>

            <figcaption>
              <strong>{profile.name}</strong>
              <span>
                Data Analyst · AI/ML Engineer · Python Developer
              </span>
            </figcaption>
          </figure>
        </div>

        <div className="hero-bottom">
          <div className="metric-strip">
            {profile.heroStats.map((stat) => (
              <div
                key={stat.label}
                className="metric-item"
              >
                <strong>{stat.value}</strong>
                <span>{stat.label}</span>
              </div>
            ))}
          </div>

          <a href="#experience" className="text-link">
            My Experience <ArrowDownRight size={16} />
          </a>
        </div>
      </div>
    </section>
  );
}

/* -------------------------------------------------------------------------- */
/* Contact Form                                                               */
/* -------------------------------------------------------------------------- */

function ContactForm() {
  const formRef = useRef<HTMLFormElement>(null);

  const [status, setStatus] =
    useState<ContactStatus>("idle");

  const [draftOpened, setDraftOpened] = useState(false);

  const submit = async (
    event: FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault();

    const form = formRef.current;

    if (!form) return;

    const values = Object.fromEntries(
      new FormData(form).entries()
    );

    // Honeypot check. Real bots that fill this field are rejected.
    if (String(values.website || "").trim()) {
      form.reset();
      setStatus("sent");
      return;
    }

    setStatus("sending");
    setDraftOpened(false);

    try {
      const response = await fetch("/api/contact", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(values),
      });

      if (!response.ok) {
        throw new Error("Contact request failed");
      }

      form.reset();
      setStatus("sent");
    } catch (error) {
      console.error("Contact form error:", error);
      setStatus("error");
    }
  };

  const createEmailDraft = () => {
    const form = formRef.current;

    if (!form) return;

    const formData = new FormData(form);

    const name = String(
      formData.get("name") || ""
    );

    const email = String(
      formData.get("email") || ""
    );

    const message = String(
      formData.get("message") || ""
    );

    if (!name.trim() || !email.trim() || !message.trim()) {
      form.reportValidity();
      return;
    }

    const subject = encodeURIComponent(
      `Portfolio Inquiry from ${name}`
    );

    const body = encodeURIComponent(
      `Name: ${name}\nEmail: ${email}\n\nMessage:\n${message}`
    );

    const mailto = `mailto:${profile.email}?subject=${subject}&body=${body}`;

    window.location.href = mailto;

    setDraftOpened(true);
  };

  return (
    <form
      ref={formRef}
      onSubmit={submit}
      className="contact-form"
    >
      <h3>Start a Conversation</h3>

      <p className="form-note">
        Your message goes straight to my inbox.
      </p>

      {/* Honeypot field for basic spam detection */}
      <input
        type="text"
        name="website"
        tabIndex={-1}
        autoComplete="off"
        aria-hidden="true"
        style={{
          position: "absolute",
          left: "-9999px",
          width: 1,
          height: 1,
          opacity: 0,
        }}
      />

      <div className="form-row">
        <label htmlFor="contact-name">
          Name

          <input
            id="contact-name"
            required
            name="name"
            autoComplete="name"
            placeholder="Your name"
            maxLength={100}
          />
        </label>

        <label htmlFor="contact-email">
          Email

          <input
            id="contact-email"
            required
            type="email"
            name="email"
            autoComplete="email"
            placeholder="you@example.com"
            maxLength={254}
          />
        </label>
      </div>

      <label htmlFor="contact-message">
        Message

        <textarea
          id="contact-message"
          required
          name="message"
          rows={5}
          placeholder="Tell me about the role or project."
          maxLength={5000}
        />
      </label>

      <button
        type="submit"
        className="button button-primary"
        disabled={status === "sending"}
      >
        {status === "sending"
          ? "Sending..."
          : "Send Message"}

        <Send size={16} />
      </button>

      <button
        type="button"
        className="button button-secondary"
        onClick={createEmailDraft}
      >
        Create Email Draft
        <Send size={16} />
      </button>

      <p
        className="form-status"
        role="status"
        aria-live="polite"
      >
        {status === "sent" &&
          "Message sent. I will reply to your email soon."}

        {status === "error" &&
          "Could not send. Please try again or use the email link on the left."}

        {draftOpened &&
          "Your email app should open with a draft. You can also use the email link above."}
      </p>
    </form>
  );
}

/* -------------------------------------------------------------------------- */
/* Main Page                                                                  */
/* -------------------------------------------------------------------------- */

export default function Home() {
  const [selectedProject, setSelectedProject] =
    useState<Project | null>(null);

  const [projectFilter, setProjectFilter] =
    useState<ProjectFilter>("All work");

  const closeProject = useCallback(() => {
    setSelectedProject(null);
  }, []);

  const filteredProjects =
    projectFilter === "All work"
      ? projects
      : projects.filter((project) =>
        project.disciplines.includes(
          projectFilter as Discipline
        )
      );

  return (
    <>
      <a className="skip-link" href="#main-content">
        Skip to content
      </a>

      <Header />

      <main id="main-content" tabIndex={-1}>
        <Hero />

        {/* EXPERIENCE */}
        <section
          id="experience"
          className="section-wrap section-tint"
        >
          <div className="container">
            <SectionIntro
              index="02"
              eyebrow="Experience"
              title="AI Engineering in Practice"
              copy="At Xflow Research, I worked on document intelligence and identity verification, connecting OCR, biometrics, and Python backend workflows."
            />

            {experience.map((item) => (
              <article
                key={item.company}
                className="experience-card"
              >
                <div className="experience-period">
                  <span>{item.period}</span>
                  <span>{item.location}</span>
                </div>

                <div>
                  <h3>{item.role}</h3>

                  <p className="company-name">
                    {item.company}
                  </p>

                  <ul className="experience-points">
                    {item.points.map((point) => (
                      <li key={point}>
                        <Check size={17} />
                        {point}
                      </li>
                    ))}
                  </ul>
                </div>
              </article>
            ))}
          </div>
        </section>

        {/* PROJECTS */}
        <section
          id="projects"
          className="section-wrap"
        >
          <div className="container">
            <SectionIntro
              index="03"
              eyebrow="Projects"
              title="Selected Work"
              copy="These projects span business analytics, applied machine learning, and Python applications. Explore the results, technical decisions, and supporting work."
            />

            <div
              className="project-browser"
              role="group"
              aria-label="Filter projects by discipline"
            >
              {projectFilters.map((filter) => {
                const count =
                  filter === "All work"
                    ? projects.length
                    : projects.filter((project) =>
                      project.disciplines.includes(
                        filter as Discipline
                      )
                    ).length;

                return (
                  <button
                    key={filter}
                    type="button"
                    onClick={() => setProjectFilter(filter)}
                    aria-pressed={projectFilter === filter}
                    className="project-filter"
                  >
                    {filter}
                    <span>{count}</span>
                  </button>
                );
              })}
            </div>

            <p className="project-count" role="status">
              Showing {filteredProjects.length} of{" "}
              {projects.length} projects
            </p>

            <div className="project-grid">
              {filteredProjects.map((project) => (
                <article
                  key={project.title}
                  className="project-card"
                >
                  <button
                    type="button"
                    className="project-preview"
                    onClick={() =>
                      setSelectedProject(project)
                    }
                    aria-label={`Preview ${project.title}`}
                    aria-haspopup="dialog"
                  >
                    <ProjectCover project={project} />

                    <span className="preview-hint">
                      View project <ArrowUpRight size={14} />
                    </span>
                  </button>

                  <div className="project-content">
                    <p className="project-type">
                      {project.type}
                    </p>

                    <h3>{project.title}</h3>

                    <p className="project-description">
                      {project.description}
                    </p>

                    <div className="tag-list">
                      {project.tags.map((tag) => (
                        <span key={tag} className="tag">
                          {tag}
                        </span>
                      ))}
                    </div>

                    <div className="project-bottom">
                      <p className="project-impact">
                        {project.impact}
                      </p>

                      <div className="project-actions">
                        <ProjectLinks project={project} />

                        <button
                          type="button"
                          onClick={() =>
                            setSelectedProject(project)
                          }
                          className="text-link"
                          aria-label={`Details for ${project.title}`}
                          aria-haspopup="dialog"
                        >
                          Details <ChevronRight size={16} />
                        </button>
                      </div>
                    </div>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>

        {/* EDUCATION */}
        <section
          id="education"
          className="section-wrap section-tint"
        >
          <div className="container">
            <SectionIntro
              index="04"
              eyebrow="Education & Learning"
              title="An Engineering Foundation"
              copy="My Computer Systems Engineering degree grounds my work in software and intelligent systems. I continue building applied skills in analytics, cybersecurity, and Python."
            />

            <div className="education-grid">
              {education.map((item) => (
                <article
                  className="education-card"
                  key={item.degree}
                >
                  <GraduationCap
                    className="education-watermark"
                    size={156}
                    strokeWidth={1}
                    aria-hidden="true"
                  />

                  <span className="skill-icon">
                    <GraduationCap size={24} />
                  </span>

                  <h3>{item.degree}</h3>

                  <p>{item.school}</p>

                  <p className="secondary-text">
                    {item.period}
                  </p>

                  <span className="tag">
                    {item.result}
                  </span>

                  {item.board && (
                    <p className="secondary-text">
                      {item.board}
                    </p>
                  )}
                </article>
              ))}
            </div>

            <div className="credentials">
              <h3 className="credential-heading">
                Certifications
              </h3>

              <div className="cert-grid">
                {certifications.map((cert) => (
                  <article
                    key={cert.title}
                    className="cert-card"
                  >
                    {cert.image ? (
                      <a
                        className="cert-thumb"
                        href={cert.image}
                        target="_blank"
                        rel="noreferrer"
                        aria-label={`View ${cert.title} certificate (opens in a new tab)`}
                      >
                        <Image
                          src={cert.image}
                          alt=""
                          fill
                          sizes="100px"
                          className="object-contain"
                        />
                      </a>
                    ) : (
                      <div className="cert-thumb cert-placeholder">
                        <Code2 size={24} />
                      </div>
                    )}

                    <div className="cert-copy">
                      <span>{cert.provider}</span>

                      <h4>{cert.title}</h4>

                      <p>{cert.date}</p>
                    </div>
                  </article>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* SKILLS */}
        <section
          id="skills"
          className="section-wrap"
        >
          <div className="container">
            <SectionIntro
              eyebrow="Skills & Tools"
              title="The Tools Behind the Work"
              copy="I use Python throughout my workflow: preparing and analyzing data, developing models, and building the APIs and services that make them accessible."
            />

            <div className="skills-grid">
              {skillGroups.map((group) => {
                const Icon =
                  skillIcons[
                  group.icon as keyof typeof skillIcons
                  ] ?? Code2;

                return (
                  <article
                    key={group.label}
                    className="skill-card"
                  >
                    <span className="skill-icon">
                      <Icon size={22} />
                    </span>

                    <h3>{group.label}</h3>

                    <div className="tag-list">
                      {group.items.map((item) => (
                        <span key={item} className="tag">
                          {item}
                        </span>
                      ))}
                    </div>
                  </article>
                );
              })}
            </div>

            <article className="publication-panel">
              <div>
                <p className="eyebrow">
                  Published Research · {publication.year}
                </p>

                <h3>{publication.title}</h3>

                <p>{publication.description}</p>

                <p className="secondary-text">
                  {publication.publisher}
                </p>
              </div>

              <a
                href={publication.url}
                target="_blank"
                rel="noreferrer"
                className="text-link"
              >
                Read Publication <ArrowUpRight size={16} />
              </a>
            </article>
          </div>
        </section>

        {/* CONTACT */}
        <section
          id="contact"
          className="section-wrap section-tint"
        >
          <div className="container contact-grid">
            <div>
              <p className="eyebrow">
                <span>05</span>
                Contact
              </p>

              <h2>Let's Work Together</h2>

              <p className="section-copy">
                I'm open to opportunities in data analysis,
                AI/ML engineering, and Python development.
                If my work fits your team or a project you
                have in mind, I'd be glad to hear from you.
              </p>

              <div className="contact-details">
                <a
                  href={`mailto:${profile.email}`}
                  className="contact-link"
                >
                  <Mail size={19} />
                  {profile.email}
                </a>

                <a
                  href={`tel:${profile.phone.replaceAll(" ", "")}`}
                  className="contact-link"
                >
                  <Phone size={19} />
                  {profile.phone}
                </a>

                <p className="secondary-text">
                  <MapPin size={17} />
                  {profile.location} · Open to relocation
                </p>
              </div>

              <div className="social-links">
                <a
                  href={profile.github}
                  target="_blank"
                  rel="noreferrer"
                  className="text-link"
                >
                  <Github size={18} />
                  GitHub <ArrowUpRight size={14} />
                </a>

                <a
                  href={profile.linkedin}
                  target="_blank"
                  rel="noreferrer"
                  className="text-link"
                >
                  <Linkedin size={18} />
                  LinkedIn <ArrowUpRight size={14} />
                </a>
              </div>
            </div>

            <ContactForm />
          </div>
        </section>
      </main>

      {/* FOOTER */}
      <footer className="site-footer">
        <div className="container">
          <p>
            © {new Date().getFullYear()} {profile.name}

            <span>
              Data Analysis · AI/ML Engineering · Python Development
            </span>
          </p>

          <a href="#about" className="text-link">
            Back to Top <ArrowUpRight size={15} />
          </a>
        </div>
      </footer>

      {/* PROJECT DETAILS MODAL */}
      {selectedProject && (
        <ProjectModal
          project={selectedProject}
          onClose={closeProject}
        />
      )}
    </>
  );
}
