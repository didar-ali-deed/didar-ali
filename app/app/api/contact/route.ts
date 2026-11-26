
import { NextResponse } from "next/server";

export const runtime = "nodejs";

const MAX_BODY_SIZE = 16_000;

const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function escapeHtml(value: string): string {
 return value
  .replace(/&/g, "&amp;")
  .replace(/</g, "&lt;")
  .replace(/>/g, "&gt;")
  .replace(/"/g, "&quot;")
  .replace(/'/g, "&#039;");
}

function jsonError(message: string, status: number) {
 return NextResponse.json(
  { ok: false, error: message },
  { status }
 );
}

export async function POST(request: Request) {
 // 1. Check request content type.
 const contentType = request.headers.get("content-type");

 if (!contentType?.includes("application/json")) {
  return jsonError("Content-Type must be application/json.", 415);
 }

 // 2. Check declared request size.
 const contentLength = Number(
  request.headers.get("content-length") || 0
 );

 if (contentLength > MAX_BODY_SIZE) {
  return jsonError("Request is too large.", 413);
 }

 // 3. Parse request.
 let data: unknown;

 try {
  const body = await request.text();

  if (new TextEncoder().encode(body).length > MAX_BODY_SIZE) {
   return jsonError("Request is too large.", 413);
  }

  data = JSON.parse(body);
 } catch {
  return jsonError("Invalid request.", 400);
 }

 if (
  !data ||
  typeof data !== "object" ||
  Array.isArray(data)
 ) {
  return jsonError("Invalid request.", 400);
 }

 const form = data as Record<string, unknown>;

 // 4. Honeypot spam protection.
 if (typeof form.website === "string" && form.website.trim()) {
  return NextResponse.json({ ok: true });
 }

 // 5. Validate input types.
 if (
  typeof form.name !== "string" ||
  typeof form.email !== "string" ||
  typeof form.message !== "string"
 ) {
  return jsonError("Invalid form data.", 400);
 }

 // 6. Normalize and limit input.
 const name = form.name.trim().slice(0, 100);
 const email = form.email.trim().slice(0, 254);
 const message = form.message.trim().slice(0, 5000);

 // 7. Validate required fields.
 if (
  !name ||
  !message ||
  !emailPattern.test(email)
 ) {
  return jsonError(
   "Please complete all fields with a valid email.",
   400
  );
 }

 // 8. Validate email configuration.
 const apiKey = process.env.RESEND_API_KEY;
 const to = process.env.CONTACT_TO;
 const from =
  process.env.CONTACT_FROM ||
  "Portfolio <onboarding@resend.dev>";

 if (!apiKey || !to) {
  console.error("Contact API: Missing Resend configuration.");

  return jsonError(
   "Email service is not configured.",
   500
  );
 }

 // 9. Prepare email.
 const safeName = escapeHtml(name);
 const safeEmail = escapeHtml(email);
 const safeMessage = escapeHtml(message).replace(/\n/g, "<br>");

 const emailPayload = {
  from,
  to: [to],
  reply_to: email,
  subject: `Portfolio inquiry from ${name}`,
  text: `${message}\n\nFrom: ${name} <${email}>`,
  html: `
      <div style="font-family: Arial, sans-serif; line-height: 1.6;">
        <h2>New Portfolio Inquiry</h2>

        <p><strong>Name:</strong> ${safeName}</p>

        <p><strong>Email:</strong> ${safeEmail}</p>

        <hr />

        <h3>Message</h3>

        <p>${safeMessage}</p>
      </div>
    `,
 };

 // 10. Send through Resend.
 try {
  const response = await fetch(
   "https://api.resend.com/emails",
   {
    method: "POST",
    headers: {
     Authorization: `Bearer ${apiKey}`,
     "Content-Type": "application/json",
    },
    body: JSON.stringify(emailPayload),
    signal: AbortSignal.timeout(15000),
   }
  );

  if (!response.ok) {
   const errorDetails = await response.text();

   console.error(
    "Resend API error:",
    response.status,
    errorDetails
   );

   return jsonError(
    "Could not send your message. Please try again.",
    502
   );
  }

  return NextResponse.json({
   ok: true,
   message: "Your message was sent successfully.",
  });
 } catch (error) {
  console.error("Email delivery failed:", error);

  return jsonError(
   "Email service is temporarily unavailable.",
   502
  );
 }
}
