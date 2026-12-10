import type { Metadata } from "next";
import { guardedWorkspace } from "@/components/workspace";

export const metadata: Metadata = { title: "Create Blood Request" };

export default function Page() {
  return guardedWorkspace("new");
}
