import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Sparkles } from "lucide-react";
import { Button, Card, Input, Select } from "@/components/ui";
import { apiRequest } from "@/lib/api";
import { useAuth } from "@/lib/auth";

function AuthShell({ title, subtitle, children }: { title: string; subtitle: string; children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-[#F6F6EA] px-4 py-12">
      <Link to="/" className="mb-6 flex items-center gap-2.5">
        <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#9A6164] text-[#F6F6EA]">
          <Sparkles className="h-4 w-4" />
        </span>
        <span className="text-xl font-bold text-[#352C29]">MusePilot</span>
      </Link>
      <Card className="w-full max-w-md bg-[#FAF9F2] p-7">
        <h1 className="text-2xl font-bold text-[#352C29]">{title}</h1>
        <p className="mt-1 text-sm text-[#806B60]">{subtitle}</p>
        <div className="mt-6">{children}</div>
      </Card>
    </div>
  );
}

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [otp, setOtp] = useState("");
  const [needsMfa, setNeedsMfa] = useState(false);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      await login(email, password, needsMfa ? otp : undefined);
      navigate("/dashboard");
    } catch (err: any) {
      if (err.message?.toLowerCase().includes("mfa")) {
        setNeedsMfa(true);
      }
      setError(err.message || "Login failed.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthShell title="Welcome back" subtitle="Sign in to your MusePilot creator workspace.">
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && <div className="rounded-xl bg-[#1E1C18] px-3.5 py-2.5 text-xs text-[#F6F6EA]">{error}</div>}
        <div>
          <label className="mb-1 block text-xs font-medium text-[#352C29]">Email</label>
          <Input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="creator@studio.in" />
        </div>
        <div>
          <label className="mb-1 block text-xs font-medium text-[#352C29]">Password</label>
          <Input type="password" required value={password} onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" />
        </div>
        {needsMfa && (
          <div>
            <label className="mb-1 block text-xs font-medium text-[#352C29]">Authenticator 2FA Code</label>
            <Input value={otp} onChange={(e) => setOtp(e.target.value)} placeholder="6-digit code" />
          </div>
        )}
        <Button type="submit" className="w-full" disabled={submitting}>
          {submitting ? "Signing in..." : "Sign In"}
        </Button>
      </form>
      <div className="mt-5 flex items-center justify-between text-xs text-[#806B60]">
        <Link to="/forgot-password" className="hover:text-[#352C29]">Forgot password?</Link>
        <Link to="/signup" className="font-medium text-[#9A6164] hover:underline">Create account</Link>
      </div>
    </AuthShell>
  );
}

export function SignupPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("creator");
  const [workspaceName, setWorkspaceName] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    if (password.length < 8) {
      setError("Password must be at least 8 characters.");
      return;
    }
    setSubmitting(true);
    try {
      await register({ email, full_name: fullName, password, role, workspace_name: workspaceName });
      navigate("/dashboard");
    } catch (err: any) {
      setError(err.message || "Registration failed.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthShell title="Create your workspace" subtitle="Start managing growth, brand deals & creator taxes.">
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && <div className="rounded-xl bg-[#1E1C18] px-3.5 py-2.5 text-xs text-[#F6F6EA]">{error}</div>}
        <div>
          <label className="mb-1 block text-xs font-medium">Full Name</label>
          <Input required value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="Aarav Sharma" />
        </div>
        <div>
          <label className="mb-1 block text-xs font-medium">Email</label>
          <Input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="aarav@creator.in" />
        </div>
        <div>
          <label className="mb-1 block text-xs font-medium">Password (min 8 chars)</label>
          <Input type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} />
        </div>
        <div>
          <label className="mb-1 block text-xs font-medium">Account Role</label>
          <Select value={role} onChange={(e) => setRole(e.target.value)}>
            <option value="creator">Individual Creator</option>
            <option value="agency_owner">Agency Owner</option>
            <option value="agency_manager">Agency Manager</option>
            <option value="finance_manager">Finance Manager</option>
          </Select>
        </div>
        <div>
          <label className="mb-1 block text-xs font-medium">Studio / Agency Name (Optional)</label>
          <Input value={workspaceName} onChange={(e) => setWorkspaceName(e.target.value)} placeholder="Studio Aarav" />
        </div>
        <Button type="submit" className="w-full" disabled={submitting}>
          {submitting ? "Creating workspace..." : "Get Started"}
        </Button>
      </form>
      <p className="mt-5 text-center text-xs text-[#806B60]">
        Already have an account? <Link to="/login" className="font-medium text-[#9A6164] hover:underline">Sign in</Link>
      </p>
    </AuthShell>
  );
}

export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState("");
  const [devToken, setDevToken] = useState("");

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiRequest<{ detail: string; reset_token?: string }>("/auth/forgot-password/", {
      method: "POST",
      skipAuth: true,
      body: JSON.stringify({ email }),
    });
    setMsg(res.detail);
    if (res.reset_token) setDevToken(res.reset_token);
  };

  return (
    <AuthShell title="Reset password" subtitle="We'll send a 1-hour reset token to your email.">
      <form onSubmit={submit} className="space-y-4">
        {msg && <div className="rounded-xl bg-[#E2CBC0] px-3.5 py-2.5 text-xs text-[#352C29]">{msg}</div>}
        {devToken && (
          <div className="rounded-xl border border-[#9A6164]/30 bg-[#F6F6EA] p-3 text-xs">
            Dev reset token: <code className="font-mono font-semibold">{devToken}</code>
          </div>
        )}
        <Input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" />
        <Button type="submit" className="w-full">Send Reset Link</Button>
      </form>
      <div className="mt-4 flex justify-between text-xs text-[#806B60]">
        <Link to="/reset-password" className="text-[#9A6164] hover:underline">Have a token? Reset now</Link>
        <Link to="/login">Back to login</Link>
      </div>
    </AuthShell>
  );
}

export function ResetPasswordPage() {
  const [token, setToken] = useState("");
  const [password, setPassword] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    try {
      const res = await apiRequest<{ detail: string }>("/auth/reset-password/", {
        method: "POST",
        skipAuth: true,
        body: JSON.stringify({ token, password }),
      });
      setMsg(res.detail);
    } catch (e: any) {
      setErr(e.message);
    }
  };

  return (
    <AuthShell title="Set new password" subtitle="Enter your reset token and new password.">
      <form onSubmit={submit} className="space-y-4">
        {err && <div className="rounded-xl bg-[#1E1C18] px-3 py-2 text-xs text-[#F6F6EA]">{err}</div>}
        {msg && <div className="rounded-xl bg-[#E2CBC0] px-3 py-2 text-xs text-[#352C29]">{msg}</div>}
        <Input required value={token} onChange={(e) => setToken(e.target.value)} placeholder="Reset token" />
        <Input type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="New password" />
        <Button type="submit" className="w-full">Update Password</Button>
      </form>
      <p className="mt-4 text-center text-xs"><Link to="/login" className="text-[#9A6164]">Back to login</Link></p>
    </AuthShell>
  );
}

export function VerifyEmailPage() {
  const [token, setToken] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    try {
      const res = await apiRequest<{ detail: string }>("/auth/verify-email/", {
        method: "POST",
        skipAuth: true,
        body: JSON.stringify({ token }),
      });
      setMsg(res.detail);
    } catch (e: any) {
      setErr(e.message);
    }
  };

  return (
    <AuthShell title="Verify your email" subtitle="Paste the verification token sent to your inbox.">
      <form onSubmit={submit} className="space-y-4">
        {err && <div className="rounded-xl bg-[#1E1C18] px-3 py-2 text-xs text-[#F6F6EA]">{err}</div>}
        {msg && <div className="rounded-xl bg-[#E2CBC0] px-3 py-2 text-xs text-[#352C29]">{msg}</div>}
        <Input required value={token} onChange={(e) => setToken(e.target.value)} placeholder="Verification token" />
        <Button type="submit" className="w-full">Verify Email</Button>
      </form>
      <p className="mt-4 text-center text-xs"><Link to="/dashboard" className="text-[#9A6164]">Go to dashboard</Link></p>
    </AuthShell>
  );
}
