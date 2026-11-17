import React, { useState } from "react";
import {
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { signup } from "../api";
import { useAuth } from "../AuthContext";
import { Button, colors, ErrorText, Field, styles as ui } from "../ui";

export default function AuthScreen() {
  const { login } = useAuth();
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [form, setForm] = useState({
    email: "",
    password: "",
    username: "",
    first_name: "",
    last_name: "",
  });
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const set = (k: keyof typeof form) => (v: string) =>
    setForm((f) => ({ ...f, [k]: v }));

  async function submit() {
    setError(null);
    setNotice(null);
    if (!form.email.trim() || !form.password)
      return setError("Email and password are required.");
    setBusy(true);
    try {
      if (mode === "signup") {
        if (!form.username.trim()) throw new Error("Username is required.");
        await signup({
          ...form,
          email: form.email.trim(),
          username: form.username.trim(),
        });
      }
      await login(form.email.trim(), form.password);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  const isSignup = mode === "signup";

  return (
    <KeyboardAvoidingView
      behavior={Platform.OS === "ios" ? "padding" : undefined}
      style={{ flex: 1 }}
    >
      <ScrollView
        contentContainerStyle={s.container}
        keyboardShouldPersistTaps="handled"
      >
        <View style={[ui.card, s.card]}>
          <Text style={s.title}>Task Manager</Text>
          <Text style={s.subtitle}>
            {isSignup ? "Create an account" : "Sign in to your account"}
          </Text>

          <ErrorText message={error} />
          {notice && <Text style={s.notice}>{notice}</Text>}

          {isSignup && (
            <>
              <Field
                label="Username"
                value={form.username}
                onChangeText={set("username")}
                autoCapitalize="none"
              />
              <View style={s.row}>
                <View style={{ flex: 1 }}>
                  <Field
                    label="First name"
                    value={form.first_name}
                    onChangeText={set("first_name")}
                  />
                </View>
                <View style={{ flex: 1 }}>
                  <Field
                    label="Last name"
                    value={form.last_name}
                    onChangeText={set("last_name")}
                  />
                </View>
              </View>
            </>
          )}
          <Field
            label="Email"
            value={form.email}
            onChangeText={set("email")}
            autoCapitalize="none"
            keyboardType="email-address"
            autoComplete="email"
          />
          <Field
            label="Password"
            value={form.password}
            onChangeText={set("password")}
            secureTextEntry
            onSubmitEditing={submit}
            autoComplete={isSignup ? "new-password" : "current-password"}
          />

          <Button
            title={isSignup ? "Create account" : "Sign in"}
            onPress={submit}
            loading={busy}
          />
          <Button
            variant="ghost"
            style={{ marginTop: 8 }}
            title={
              isSignup
                ? "Already have an account? Sign in"
                : "New here? Create an account"
            }
            onPress={() => {
              setMode(isSignup ? "login" : "signup");
              setError(null);
            }}
          />
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const s = StyleSheet.create({
  container: {
    flexGrow: 1,
    justifyContent: "center",
    alignItems: "center",
    padding: 16,
  },
  card: { width: "100%", maxWidth: 420 },
  title: { fontSize: 26, fontWeight: "700", color: colors.text },
  subtitle: {
    fontSize: 15,
    color: colors.muted,
    marginTop: 4,
    marginBottom: 20,
  },
  row: { flexDirection: "row", gap: 12 },
  notice: {
    color: colors.success,
    backgroundColor: colors.successBg,
    padding: 10,
    borderRadius: 8,
    marginBottom: 14,
  },
});
