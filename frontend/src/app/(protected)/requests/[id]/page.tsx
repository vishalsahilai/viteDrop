import type { Metadata } from "next";
import { guardedWorkspace } from "@/components/workspace";

export const metadata: Metadata = { title: "Request Details" };

export default async function Page({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return guardedWorkspace("details", `/requests/${encodeURIComponent(id)}`);
}
