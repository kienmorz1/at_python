import React, { useCallback, useEffect, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  FlatList,
  Platform,
  Pressable,
  RefreshControl,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import { deleteTask, listTasks, Task, updateTask } from "../api";
import { useAuth } from "../AuthContext";
import { Button, colors, ErrorText, styles as ui } from "../ui";
import TaskEditor from "./TaskEditor";

const PAGE_SIZE = 10;

type Status = "any" | "pending" | "done";

function confirmAction(message: string): Promise<boolean> {
  if (Platform.OS === "web") return Promise.resolve(window.confirm(message));
  return new Promise((resolve) =>
    Alert.alert("Confirm", message, [
      { text: "Cancel", style: "cancel", onPress: () => resolve(false) },
      { text: "Delete", style: "destructive", onPress: () => resolve(true) },
    ]),
  );
}

function useDebounced<T>(value: T, ms = 350) {
  const [v, setV] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setV(value), ms);
    return () => clearTimeout(t);
  }, [value, ms]);
  return v;
}

export default function TasksScreen() {
  const { user, logout } = useAuth();

  const [status, setStatus] = useState<Status>("any");
  const [newestFirst, setNewestFirst] = useState(true);
  const [search, setSearch] = useState("");
  const debouncedSearch = useDebounced(search.trim());
  const [page, setPage] = useState(0);

  const [nonce, setNonce] = useState(0); // bump to force a reload
  const reload = useCallback(() => setNonce((n) => n + 1), []);
  const [actionError, setActionError] = useState<string | null>(null);

  const [editorOpen, setEditorOpen] = useState(false);
  const [editing, setEditing] = useState<Task | null>(null);

  // Filter setters also reset to the first page.
  const onStatus = (v: Status) => (setStatus(v), setPage(0));
  const onSearch = (v: string) => (setSearch(v), setPage(0));
  const toggleOrder = () => (setNewestFirst((v) => !v), setPage(0));

  const queryKey = JSON.stringify({
    status,
    newestFirst,
    debouncedSearch,
    page,
    nonce,
  });
  const [result, setResult] = useState<{
    key: string;
    tasks: Task[];
    count: number;
    error: string | null;
  }>({
    key: "",
    tasks: [],
    count: 0,
    error: null,
  });
  const loading = result.key !== queryKey;
  const { tasks, count } = result;
  const error = actionError ?? result.error;

  useEffect(() => {
    let cancelled = false;
    const completed = status === "any" ? undefined : status === "done";
    (async () => {
      let next: Omit<typeof result, "key">;
      try {
        // The backend scopes /tasks/ to the logged-in user.
        const data = await listTasks({
          limit: PAGE_SIZE,
          offset: page * PAGE_SIZE,
          title: debouncedSearch || undefined,
          completed,
          ordering: newestFirst ? "-created_at" : "created_at",
        });
        next = { tasks: data.results, count: data.count, error: null };
      } catch (e) {
        next = {
          tasks: [],
          count: 0,
          error: e instanceof Error ? e.message : String(e),
        };
      }
      if (!cancelled) setResult({ key: queryKey, ...next });
    })();
    return () => {
      cancelled = true;
    };
  }, [queryKey, status, newestFirst, debouncedSearch, page]);

  async function toggle(task: Task) {
    setActionError(null);
    // optimistic update
    setResult((r) => ({
      ...r,
      tasks: r.tasks.map((t) =>
        t.id === task.id ? { ...t, completed: !t.completed } : t,
      ),
    }));
    try {
      await updateTask(task.id, { completed: !task.completed });
      if (status !== "any") reload();
    } catch (e) {
      setActionError(e instanceof Error ? e.message : String(e));
      reload();
    }
  }

  async function remove(task: Task) {
    if (!(await confirmAction(`Delete "${task.title}"?`))) return;
    setActionError(null);
    try {
      await deleteTask(task.id);
      // step back a page if we just emptied the last one
      if (tasks.length === 1 && page > 0) setPage(page - 1);
      else reload();
    } catch (e) {
      setActionError(e instanceof Error ? e.message : String(e));
    }
  }

  const pages = Math.max(1, Math.ceil(count / PAGE_SIZE));
  const displayName =
    [user?.first_name, user?.last_name].filter(Boolean).join(" ") ||
    user?.username;

  return (
    <View style={s.screen}>
      <View style={s.header}>
        <View style={s.headerInner}>
          <Text style={s.brand}>Task Manager</Text>
          <View style={s.headerRight}>
            <Text style={s.userText} numberOfLines={1}>
              {displayName}
            </Text>
            <Button
              small
              variant="secondary"
              title="Log out"
              onPress={logout}
            />
          </View>
        </View>
      </View>

      <FlatList
        data={tasks}
        keyExtractor={(t) => String(t.id)}
        contentContainerStyle={s.content}
        refreshControl={
          <RefreshControl refreshing={false} onRefresh={reload} />
        }
        ListHeaderComponent={
          <View>
            <View style={s.titleRow}>
              <Text style={s.h1}>My tasks</Text>
              <Button
                title="+ New task"
                onPress={() => {
                  setEditing(null);
                  setEditorOpen(true);
                }}
              />
            </View>

            <View style={s.toolbar}>
              <Segmented
                value={status}
                onChange={onStatus}
                options={[
                  { value: "any", label: "Any" },
                  { value: "pending", label: "Pending" },
                  { value: "done", label: "Done" },
                ]}
              />
              <Button
                small
                variant="secondary"
                title={newestFirst ? "Newest first ↓" : "Oldest first ↑"}
                onPress={toggleOrder}
              />
            </View>
            <TextInput
              value={search}
              onChangeText={onSearch}
              placeholder="Search by title…"
              placeholderTextColor={colors.muted}
              style={[ui.input, { marginBottom: 16 }]}
            />
            <ErrorText message={error} />
            {loading && (
              <ActivityIndicator
                style={{ marginVertical: 24 }}
                color={colors.primary}
              />
            )}
          </View>
        }
        ListEmptyComponent={
          loading ? undefined : (
            <View style={s.empty}>
              <Text style={s.emptyText}>No tasks found.</Text>
            </View>
          )
        }
        renderItem={({ item }) => (
          <TaskRow
            task={item}
            onToggle={() => toggle(item)}
            onEdit={() => {
              setEditing(item);
              setEditorOpen(true);
            }}
            onDelete={() => remove(item)}
          />
        )}
        ItemSeparatorComponent={() => <View style={{ height: 10 }} />}
        ListFooterComponent={
          count > 0 ? (
            <View style={s.pager}>
              <Button
                small
                variant="secondary"
                title="‹ Prev"
                disabled={page === 0}
                onPress={() => setPage(page - 1)}
              />
              <Text style={s.pagerText}>
                Page {page + 1} of {pages} · {count} task
                {count === 1 ? "" : "s"}
              </Text>
              <Button
                small
                variant="secondary"
                title="Next ›"
                disabled={page + 1 >= pages}
                onPress={() => setPage(page + 1)}
              />
            </View>
          ) : undefined
        }
      />

      {editorOpen && (
        <TaskEditor
          task={editing}
          onClose={() => setEditorOpen(false)}
          onSaved={() => {
            setEditorOpen(false);
            reload();
          }}
        />
      )}
    </View>
  );
}

function TaskRow({
  task,
  onToggle,
  onEdit,
  onDelete,
}: {
  task: Task;
  onToggle: () => void;
  onEdit: () => void;
  onDelete: () => void;
}) {
  return (
    <View style={[ui.card, s.row]}>
      <Pressable
        accessibilityRole="checkbox"
        accessibilityState={{ checked: task.completed }}
        onPress={onToggle}
        style={[s.check, task.completed && s.checkOn]}
      >
        {task.completed && <Text style={s.checkMark}>✓</Text>}
      </Pressable>
      <View style={{ flex: 1 }}>
        <Text style={[s.taskTitle, task.completed && s.taskDone]}>
          {task.title}
        </Text>
        {!!task.description && (
          <Text style={s.taskDesc}>{task.description}</Text>
        )}
        <View style={s.meta}>
          <Text
            style={[s.badge, task.completed ? s.badgeDone : s.badgePending]}
          >
            {task.completed ? "Done" : "Pending"}
          </Text>
          <Text style={s.metaText}>
            Created {new Date(task.created_at).toLocaleString()}
          </Text>
        </View>
      </View>
      <View style={s.rowActions}>
        <Button small variant="secondary" title="Edit" onPress={onEdit} />
        <Button small variant="danger" title="Delete" onPress={onDelete} />
      </View>
    </View>
  );
}

function Segmented<T extends string>({
  value,
  onChange,
  options,
}: {
  value: T;
  onChange: (v: T) => void;
  options: { value: T; label: string }[];
}) {
  return (
    <View style={s.segmented}>
      {options.map((o) => (
        <Pressable
          key={o.value}
          onPress={() => onChange(o.value)}
          style={[s.segment, value === o.value && s.segmentOn]}
        >
          <Text style={[s.segmentText, value === o.value && s.segmentTextOn]}>
            {o.label}
          </Text>
        </Pressable>
      ))}
    </View>
  );
}

const s = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.bg },
  header: {
    backgroundColor: colors.card,
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },
  headerInner: {
    width: "100%",
    maxWidth: 860,
    alignSelf: "center",
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingHorizontal: 16,
    paddingVertical: 12,
  },
  brand: { fontSize: 18, fontWeight: "700", color: colors.text },
  headerRight: {
    flexDirection: "row",
    alignItems: "center",
    gap: 12,
    flexShrink: 1,
  },
  userText: { color: colors.muted, fontSize: 14, flexShrink: 1 },
  content: {
    width: "100%",
    maxWidth: 860,
    alignSelf: "center",
    padding: 16,
    paddingBottom: 40,
  },
  titleRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 16,
  },
  h1: { fontSize: 28, fontWeight: "700", color: colors.text },
  toolbar: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 10,
    marginBottom: 12,
    alignItems: "center",
  },
  segmented: {
    flexDirection: "row",
    backgroundColor: "#e9ebef",
    borderRadius: 8,
    padding: 3,
  },
  segment: { paddingVertical: 6, paddingHorizontal: 12, borderRadius: 6 },
  segmentOn: {
    backgroundColor: colors.card,
    shadowColor: "#000",
    shadowOpacity: 0.08,
    shadowRadius: 2,
  },
  segmentText: { fontSize: 13, color: colors.muted, fontWeight: "600" },
  segmentTextOn: { color: colors.text },
  row: {
    flexDirection: "row",
    alignItems: "flex-start",
    gap: 14,
    padding: 16,
    flexWrap: "wrap",
  },
  check: {
    width: 24,
    height: 24,
    borderRadius: 6,
    borderWidth: 2,
    borderColor: colors.border,
    alignItems: "center",
    justifyContent: "center",
    marginTop: 2,
  },
  checkOn: { backgroundColor: colors.success, borderColor: colors.success },
  checkMark: { color: "#fff", fontWeight: "800", fontSize: 14 },
  taskTitle: { fontSize: 16, fontWeight: "600", color: colors.text },
  taskDone: { textDecorationLine: "line-through", color: colors.muted },
  taskDesc: { fontSize: 14, color: colors.muted, marginTop: 4, lineHeight: 20 },
  meta: {
    flexDirection: "row",
    alignItems: "center",
    gap: 8,
    marginTop: 10,
    flexWrap: "wrap",
  },
  metaText: { fontSize: 12, color: colors.muted },
  badge: {
    fontSize: 11,
    fontWeight: "700",
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 999,
    overflow: "hidden",
  },
  badgeDone: { backgroundColor: colors.successBg, color: colors.success },
  badgePending: { backgroundColor: colors.pendingBg, color: colors.pending },
  rowActions: { flexDirection: "row", gap: 8 },
  empty: { alignItems: "center", padding: 40 },
  emptyText: { color: colors.muted, fontSize: 15 },
  pager: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 14,
    marginTop: 20,
  },
  pagerText: { color: colors.muted, fontSize: 13 },
});
