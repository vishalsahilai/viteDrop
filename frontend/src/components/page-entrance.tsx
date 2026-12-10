"use client";
import { motion, MotionConfig, useReducedMotion } from "framer-motion";
import { usePathname } from "next/navigation";
export default function PageEntrance({
  children,
}: {
  children: React.ReactNode;
}) {
  const path = usePathname();
  const reduced = useReducedMotion();
  return (
    <MotionConfig reducedMotion="user">
      <motion.div
        key={path}
        initial={reduced ? false : { opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45, ease: "easeOut" }}
      >
        {children}
      </motion.div>
    </MotionConfig>
  );
}
