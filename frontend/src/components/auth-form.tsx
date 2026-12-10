"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import {
  Building2,
  Eye,
  EyeOff,
  HeartHandshake,

} from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import {useRouter} from "next/navigation";
import {api,home,useSession,errorMessage} from "@/lib/api";
import { Button } from "./ui/button";

const baseSchema = z.object({
  email: z.email("Enter a valid email address."),
  password: z.string().min(1, "Enter your password."),
  confirmation: z.string().optional(),
  name: z.string().optional(),
  hospital: z.string().optional(),
  phone: z.string().optional(),
  bloodGroup: z.string().optional(),
  city: z.string().optional(),
  area: z.string().optional(),
  address: z.string().optional(),
  donationDate: z.string().optional(),
  firstTime: z.boolean().optional(),
  available: z.boolean().optional(),
});

type Mode = "login" | "donor" | "hospital";
type Fields = z.infer<typeof baseSchema>;

export function AuthForm({ mode }: { mode: Mode }) {
  const router=useRouter();
  const [busy,setBusy]=useState(false);
  const isLogin = mode === "login";
  const isDonor = mode === "donor";
  const schema = baseSchema.superRefine((values, ctx) => {
    if (isLogin) return;
    const required = [
      ["name", "Enter a name."],
      ["phone", "Enter a contact number."],
      ["city", "Enter a city."],
      ["area", "Enter an area."],
      ...(isDonor
        ? [["bloodGroup", "Select a blood group."]]
        : [
            ["hospital", "Enter a hospital name."],
            ["address", "Enter the hospital address."],
          ]),
    ] as const;
    for (const [field, message] of required) {
      if (!values[field as keyof Fields]?.toString().trim())
        ctx.addIssue({ code: "custom", path: [field], message });
    }
    if (values.password !== values.confirmation)
      ctx.addIssue({
        code: "custom",
        path: ["confirmation"],
        message: "Passwords must match.",
      });
  });

  const [showPassword, setShowPassword] = useState(false);
  const [message, setMessage] = useState("");
  const {
    register,
    setValue,
    watch,
    handleSubmit,
    formState: { errors },
  } = useForm<Fields>({
    resolver: zodResolver(schema),
    defaultValues: { firstTime: false, available: false },
  });
  // Registration fields describe the layout while backend validation is unavailable.
  // eslint-disable-next-line react-hooks/incompatible-library
  const firstTime = watch("firstTime");
  function field(
    name: keyof Fields,
    label: string,
    type = "text",
    autoComplete?: string,
  ) {
    return (
      <label className="field" key={name}>
        <span>{label}</span>
        <input
          type={type}
          autoComplete={autoComplete}
          maxLength={type === "date" ? undefined : 254}
          aria-invalid={!!errors[name]}
          {...register(name)}
        />
        {errors[name]?.message && (
          <small className="field-error">{errors[name].message}</small>
        )}
      </label>
    );
  }

  return (
    <>
      {!isLogin && (
        <nav className="role-selector" aria-label="Registration type">
          <Link
            href="/auth?mode=register&role=donor"
            aria-current={isDonor ? "page" : undefined}
          >
            <HeartHandshake size={19} /> Donor
          </Link>
          <Link
            href="/auth?mode=register&role=hospital"
            aria-current={!isDonor ? "page" : undefined}
          >
            <Building2 size={19} /> Hospital
          </Link>
        </nav>
      )}
      <form
        className="auth-form"
        noValidate
        onSubmit={handleSubmit(async v => {
          setBusy(true);setMessage('');
          try {
            if(!isLogin){
              if(v.password.length<8)throw new Error('Password must contain at least eight characters.');
              const body={full_name:v.name,email:v.email,password:v.password,contact_number:v.phone,city:v.city,area:v.area,
                ...(isDonor?{blood_group:v.bloodGroup,last_donation_date:v.firstTime?null:v.donationDate||null,is_available:!!v.available}:{hospital_name:v.hospital,address:v.address})};
              await api.post(`/auth/register/${isDonor?'donor':'hospital'}`,body);
            }
            const r=await api.post('/auth/login',{email:v.email,password:v.password});
            useSession.getState().set(r.data.data.user,r.data.data.access_token);router.replace(home(r.data.data.user));
          }catch(e){setMessage(errorMessage(e))}finally{setBusy(false)}
        })}
      >
        {!isLogin &&
          field(
            "name",
            isDonor ? "Full name" : "Contact person",
            "text",
            "name",
          )}
        {mode === "hospital" &&
          field("hospital", "Hospital name", "text", "organization")}
        {field("email", "Email address", "email", "email")}
        <div className="field">
          <label htmlFor="account-password">Password</label>
          <div className="password-field">
            <input
              id="account-password"
              type={showPassword ? "text" : "password"}
              autoComplete={isLogin ? "current-password" : "new-password"}
              aria-invalid={!!errors.password}
              {...register("password")}
            />
            <button
              type="button"
              aria-label={showPassword ? "Hide password" : "Show password"}
              onClick={() => setShowPassword(!showPassword)}
            >
              {showPassword ? <EyeOff size={19} /> : <Eye size={19} />}
            </button>
          </div>
          {errors.password?.message && (
            <small className="field-error">{errors.password.message}</small>
          )}
        </div>
        {!isLogin && (
          <>
            {field(
              "confirmation",
              "Confirm password",
              showPassword ? "text" : "password",
              "new-password",
            )}
            {field("phone", "Contact number", "tel", "tel")}
            {isDonor && (
              <label className="field">
                <span>Blood group</span>
                <select
                  aria-invalid={!!errors.bloodGroup}
                  defaultValue=""
                  {...register("bloodGroup")}
                >
                  <option value="" disabled>
                    Select blood group
                  </option>
                  {["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"].map(
                    (group) => (
                      <option key={group}>{group}</option>
                    ),
                  )}
                </select>
                {errors.bloodGroup?.message && (
                  <small className="field-error">
                    {errors.bloodGroup.message}
                  </small>
                )}
              </label>
            )}
            <div className="form-pair">
              {field("city", "City", "text", "address-level2")}
              {field("area", "Area", "text", "address-level3")}
            </div>
            {isDonor ? (
              <>
                {!firstTime &&
                  field("donationDate", "Last donation date", "date")}
                <label className="checkbox">
                  <input
                    type="checkbox"
                    {...register("firstTime", {
                      onChange: (event) => {
                        if (event.target.checked) setValue("donationDate", "");
                      },
                    })}
                  />{" "}
                  First-time donor
                </label>
                <label className="checkbox">
                  <input type="checkbox" {...register("available")} /> Available
                  to donate
                </label>
              </>
            ) : (
              field("address", "Hospital address", "text", "street-address")
            )}
          </>
        )}
        <Button type="submit" disabled={busy}>{busy?"Connecting…":isLogin ? "Log in" : "Create account"}</Button>
        {message && (
          <p role="status" className="field-error">
            {message}
          </p>
        )}
      </form>
    </>
  );
}
