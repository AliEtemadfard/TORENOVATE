"use client";

import type { FormEvent } from "react";
import { useRef, useState } from "react";
import Link from "next/link";

import type { Service } from "@/types/content";

type FormStatus = "idle" | "submitting" | "success" | "error";

function createIdempotencyKey() {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `${Date.now()}-${Math.random().toString(36).slice(2)}-${Math.random().toString(36).slice(2)}`;
}

export function QuoteForm({ services, selectedService, selectedProject }: {
  services: Pick<Service, "slug" | "title">[];
  selectedService?: string;
  selectedProject?: string;
}) {
  const [status, setStatus] = useState<FormStatus>("idle");
  const [message, setMessage] = useState("");
  const idempotencyKey = useRef(createIdempotencyKey());

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (status === "submitting" || status === "success") return;

    const apiUrl = process.env.NEXT_PUBLIC_API_URL;
    if (!apiUrl) {
      setStatus("error");
      setMessage("The quote service is not configured. Please contact us directly.");
      return;
    }

    setStatus("submitting");
    setMessage("");
    const form = event.currentTarget;
    const data = new FormData(form);
    const payload = Object.fromEntries(data.entries());

    try {
      const response = await fetch(`${apiUrl.replace(/\/$/, "")}/quote-requests`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...payload, idempotencyKey: idempotencyKey.current }),
      });
      if (!response.ok) {
        if (response.status === 422) {
          const error = await response.json();
          if (typeof error.detail === "string") throw new Error(error.detail);
        }
        throw new Error(response.status === 429
          ? "Too many attempts. Please wait a few minutes and try again."
          : "We could not submit your request. Please review the form and try again.");
      }
      setStatus("success");
      setMessage("Thank you. Your quote request has been received.");
      form.reset();
    } catch (error) {
      setStatus("error");
      setMessage(error instanceof Error ? error.message : "We could not submit your request.");
    }
  };

  return (
    <>
      <p id="quote-form-note">Required fields are marked. We use these details to review and respond to your inquiry. See the <Link href="/privacy">privacy policy</Link>.</p>
      {message && <p className={status === "success" ? "success-message" : "form-error"} role={status === "error" ? "alert" : "status"}>{message}</p>}
      <form className="quote-form" method="post" onSubmit={submit} aria-describedby="quote-form-note">
        {selectedProject && <input type="hidden" name="project" value={selectedProject} />}
        <label>Name *<input name="name" required autoComplete="name" minLength={2} maxLength={120} /></label>
        <label>Email *<input name="email" type="email" required autoComplete="email" maxLength={254} /></label>
        <label>Phone<input name="phone" type="tel" autoComplete="tel" maxLength={50} /></label>
        <label>Project Location<input name="location" placeholder="City or neighbourhood" maxLength={200} /></label>
        <label>Project Type
          <select name="service" defaultValue={selectedService ?? ""}>
            <option value="">Select a service</option>
            {services.map((service) => <option key={service.slug} value={service.slug}>{service.title}</option>)}
          </select>
        </label>
        <label>Expected Timing
          <select name="timing" defaultValue="">
            <option value="">Select timing</option>
            <option>Planning / exploring</option><option>Within 3 months</option>
            <option>Within 6 months</option><option>More than 6 months</option>
          </select>
        </label>
        <label className="form-field--full">Project Description *<textarea name="description" rows={5} required minLength={20} maxLength={4000} /></label>
        <label className="form-field--full">Budget / Budget Range<input name="budget" maxLength={120} placeholder="For example: $50,000-$75,000" /></label>
        <label className="form-honeypot" aria-hidden="true">Website<input name="website" tabIndex={-1} autoComplete="off" maxLength={200} /></label>
        <div className="form-field--full"><button className="button" type="submit" disabled={status === "submitting" || status === "success"}>{status === "submitting" ? "Submitting..." : status === "success" ? "Request received" : "Submit quote request"}</button></div>
      </form>
    </>
  );
}
