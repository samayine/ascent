import ServiceContact from "@/components/ServiceContact"

export default function PrivacyPolicy() {
  const sections = [
    {
      title: "1. Accounts and Sign-In",
      subsections: [
        {
          heading: "Account information",
          text: "Ascent stores your name, email address and account type. Passwords are stored as hashes. If you sign in with Google or GitHub, Ascent uses your name and verified email address to find or create your account.",
        },
        {
          heading: "Sessions and requests",
          text: "Ascent uses cookies to complete sign-in and renew your session. Blocking cookies can prevent these features from working. The service uses your IP address to limit repeated requests. Server logs may include request URLs and search terms.",
        },
      ],
    },
    {
      title: "2. Profiles and Job Postings",
      subsections: [
        {
          heading: "Candidates",
          text: "Your saved jobs, bio, education and skills stay in your workspace. You can choose a default résumé for future applications. Replacing it leaves previously submitted documents unchanged.",
        },
        {
          heading: "Employers",
          text: "Company profiles and published job listings are public. Details you provide can include your company’s name, logo, location, industry, website and description.",
        },
      ],
    },
    {
      title: "3. Applications and Access",
      subsections: [
        {
          heading: "What an Employer Sees",
          text: "When you apply, the employer who posted the job can see your name, email address, application date, status and the documents you submit. Administrators can access applications and submitted documents to manage the service.",
        },
        {
          heading: "Withdrawal",
          text: "You can withdraw an application when its status is Applied, Reviewed or Shortlisted. It stays in your history and leaves the employer’s candidate list. A résumé may still be available through another application. Withdrawal cannot recall files an employer has already downloaded.",
        },
        {
          heading: "Legal Requirements",
          text: "We may disclose your information when required by law or to protect the rights, property or safety of Ascent, its users or the public.",
        },
      ],
    },
    {
      title: "4. Data Security",
      subsections: [
        {
          heading: "Security Measures",
          text: "Ascent checks account permissions before serving a résumé. Employer access depends on a matching application for a job they manage. Company logos are publicly accessible.",
        },
        {
          heading: "Breach Notification",
          text: "In the event of a data breach that may compromise your personal information, we will notify affected users in accordance with applicable law and within a reasonable timeframe.",
        },
      ],
    },
    {
      title: "5. Your Rights and Choices",
      subsections: [
        {
          heading: "Access and Correction",
          text: "You can change your name in Settings. Candidates can edit their profile and default résumé from the dashboard. Contact the site operator to request other corrections.",
        },
        {
          heading: "Data Deletion",
          text: "Contact the site operator to request deletion of your account and associated data. Some records may need to be retained for legal compliance or to resolve disputes.",
        },
        {
          heading: "Data Portability",
          text: "Upon request, we will provide you with a copy of your personal data in a structured, machine-readable format where technically feasible.",
        },
      ],
    },
    {
      title: "6. Data Retention",
      subsections: [
        {
          heading: "Retention Periods",
          text: "Ascent keeps application history and submitted documents so you can review past submissions. Removing a default résumé or withdrawing an application does not delete the stored file. Contact the site operator for retention periods and deletion requests.",
        },
      ],
    },
    {
      title: "7. Third-Party Links",
      subsections: [
        {
          heading: "External Sites",
          text: "Ascent may contain links to third-party websites. We are not responsible for the privacy practices or content of those sites. We encourage you to review the privacy policies of any external sites you visit.",
        },
      ],
    },
    {
      title: "8. Children's Privacy",
      subsections: [
        {
          heading: "Age Restriction",
          text: "Ascent is intended for people aged 16 and older. We do not knowingly collect personal information from children under 16. If we become aware that a child has provided us with personal information, we will delete it promptly.",
        },
      ],
    },
    {
      title: "9. Changes to This Policy",
      subsections: [
        {
          heading: "Policy Updates",
          text: "We publish changes to this policy here and update the date at the top of the page. We will post a notice on Ascent for significant changes.",
        },
      ],
    },
  ]

  return (
    <div className="bg-background min-h-screen pt-16">
      <div className="border-b bg-muted/30">
        <div className="container mx-auto px-4 py-16 max-w-3xl">
          <div className="inline-flex items-center rounded-full border border-border bg-background px-3 py-1 text-xs font-medium text-muted-foreground mb-6">
            Legal
          </div>
          <h1 className="text-4xl font-bold tracking-tight text-foreground mb-3">Privacy Policy</h1>
          <p className="text-muted-foreground">
            Updated <time dateTime="2026-12-28" className="font-medium text-foreground">December 28, 2026</time>
          </p>
          <p className="mt-4 text-muted-foreground leading-relaxed max-w-2xl">
            Learn what Ascent stores, what employers see when you apply and how to manage your information.
          </p>
        </div>
      </div>

      <div className="border-b">
        <div className="container mx-auto px-4 py-8 max-w-3xl">
          <p className="text-xs font-semibold uppercase tracking-widest text-muted-foreground mb-4">Contents</p>
          <ol className="grid sm:grid-cols-2 gap-x-8 gap-y-2">
            {sections.map((s, i) => (
              <li key={i} className="text-sm text-muted-foreground hover:text-foreground transition-colors">
                <a href={`#section-${i + 1}`} className="hover:underline">{s.title}</a>
              </li>
            ))}
          </ol>
        </div>
      </div>

      <div className="container mx-auto px-4 py-16 max-w-3xl">
        <div className="space-y-12">
          {sections.map((section, i) => (
            <section key={section.title} id={`section-${i + 1}`} className="scroll-mt-24">
              <h2 className="text-xl font-semibold text-foreground mb-6">{section.title}</h2>
              <div className="space-y-6">
                {section.subsections.map((sub) => (
                  <div key={sub.heading} className="pl-4 border-l-2 border-border">
                    <h3 className="text-sm font-semibold text-foreground mb-2">{sub.heading}</h3>
                    <p className="text-muted-foreground leading-relaxed text-sm">{sub.text}</p>
                  </div>
                ))}
              </div>
              <div className="mt-8 border-b border-border/50" />
            </section>
          ))}
        </div>

        <ServiceContact />
      </div>
    </div>
  )
}
