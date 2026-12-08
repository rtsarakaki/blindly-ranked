import Link from "next/link";

export function LegalLink() {
  return (
    <p className="legal-link">
      <Link href="/privacidade">Política de privacidade</Link>
    </p>
  );
}
