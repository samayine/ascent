export default function ServiceContact() {
  const email = import.meta.env.VITE_SUPPORT_EMAIL?.trim()
  return (
    <section className="mt-12 rounded-2xl border bg-muted/50 p-6">
      <h2 className="mb-2 font-semibold">Contact</h2>
      <p className="break-words text-sm leading-relaxed text-muted-foreground">
        For questions about Ascent or requests about your data, contact{" "}
        {email ? (
          <a href={`mailto:${email}`} className="text-primary underline underline-offset-4">{email}</a>
        ) : "the organization that operates this site"}.
      </p>
    </section>
  )
}
