import React, { useState } from "react";
import { Modal, Pressable, StyleSheet, Switch, Text, View } from "react-native";
import { createTask, Task, updateTask } from "../api";
import { Button, colors, ErrorText, Field, styles as ui } from "../ui";

// Mount only while open; state is initialised from `task` on mount.
type Props = {
  task: Task | null; // null = create new
  onClose: () => void;
  onSaved: () => void;
};

export default function TaskEditor({ task, onClose, onSaved }: Props) {
  const [title, setTitle] = useState(task?.title ?? "");
  const [description, setDescription] = useState(task?.description ?? "");
  const [completed, setCompleted] = useState(task?.completed ?? false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function save() {
    if (!title.trim()) return setError("Title is required.");
    if (!description.trim()) return setError("Description is required.");
    setBusy(true);
    setError(null);
    try {
      const body = {
        title: title.trim(),
        description: description.trim(),
        completed,
      };
      if (task) await updateTask(task.id, body);
      else await createTask(body);
      onSaved();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <Modal visible transparent animationType="fade" onRequestClose={onClose}>
      <Pressable style={s.backdrop} onPress={onClose}>
        {/* inner Pressable swallows presses so clicking the card doesn't close it */}
        <Pressable style={[ui.card, s.card]} onPress={() => {}}>
          <Text style={s.title}>{task ? "Edit task" : "New task"}</Text>
          <ErrorText message={error} />
          <Field
            label="Title"
            value={title}
            onChangeText={setTitle}
            maxLength={100}
            autoFocus
          />
          <Field
            label="Description"
            value={description}
            onChangeText={setDescription}
            multiline
            numberOfLines={4}
            style={{ minHeight: 96, textAlignVertical: "top" }}
          />
          <View style={s.switchRow}>
            <Text style={ui.label}>Completed</Text>
            <Switch
              value={completed}
              onValueChange={setCompleted}
              trackColor={{ true: colors.primary }}
            />
          </View>
          <View style={s.actions}>
            <Button title="Cancel" variant="secondary" onPress={onClose} />
            <Button
              title={task ? "Save changes" : "Create task"}
              onPress={save}
              loading={busy}
            />
          </View>
        </Pressable>
      </Pressable>
    </Modal>
  );
}

const s = StyleSheet.create({
  backdrop: {
    flex: 1,
    backgroundColor: "rgba(0,0,0,0.4)",
    justifyContent: "center",
    alignItems: "center",
    padding: 16,
  },
  card: { width: "100%", maxWidth: 480 },
  title: {
    fontSize: 20,
    fontWeight: "700",
    color: colors.text,
    marginBottom: 16,
  },
  switchRow: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginBottom: 20,
  },
  actions: { flexDirection: "row", justifyContent: "flex-end", gap: 10 },
});
