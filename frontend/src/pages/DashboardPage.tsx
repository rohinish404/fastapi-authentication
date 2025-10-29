import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useDispatch } from "react-redux";
import api from "@/api";
import { logout as logoutAction } from "@/store/auth/authSlice";
import { logout } from "@/utils";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Task, TaskCreate, User } from "@/types";
import { Check, Pencil, Trash2, X, LogOut } from "lucide-react";

const DashboardPage = () => {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [user, setUser] = useState<User | null>(null);
  const [newTask, setNewTask] = useState({ title: "", description: "" });
  const [editingTask, setEditingTask] = useState<number | null>(null);
  const [editForm, setEditForm] = useState({ title: "", description: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [viewMode, setViewMode] = useState<"my-tasks" | "all-tasks">(
    "my-tasks",
  );
  const navigate = useNavigate();
  const dispatch = useDispatch();

  useEffect(() => {
    fetchUserAndTasks();
  }, [viewMode]);

  const fetchUserAndTasks = async () => {
    try {
      const userRes = await api.get<User>("/auth/me");
      setUser(userRes.data);

      let tasksRes;
      if (viewMode === "all-tasks" && userRes.data.role === "admin") {
        tasksRes = await api.get<Task[]>("/tasks/all");
      } else {
        tasksRes = await api.get<Task[]>("/tasks/");
      }
      setTasks(tasksRes.data);
    } catch (err: any) {
      setError("Failed to load data");
      console.error(err);
    }
  };

  const handleCreateTask = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const taskData: TaskCreate = {
        title: newTask.title,
        description: newTask.description,
        completed: false,
      };
      const response = await api.post<Task>("/tasks/", taskData);
      setTasks([...tasks, response.data]);
      setNewTask({ title: "", description: "" });
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to create task");
    } finally {
      setLoading(false);
    }
  };

  const handleToggleComplete = async (taskId: number, completed: boolean) => {
    try {
      if (!completed) {
        await api.patch(`/tasks/${taskId}/complete`);
      } else {
        await api.put(`/tasks/${taskId}`, { completed: false });
      }
      setTasks(
        tasks.map((task) =>
          task.id === taskId ? { ...task, completed: !completed } : task,
        ),
      );
    } catch (err: any) {
      setError("Failed to update task");
    }
  };

  const handleStartEdit = (task: Task) => {
    setEditingTask(task.id);
    setEditForm({ title: task.title, description: task.description });
  };

  const handleSaveEdit = async (taskId: number) => {
    try {
      const response = await api.put<Task>(`/tasks/${taskId}`, editForm);
      setTasks(
        tasks.map((task) => (task.id === taskId ? response.data : task)),
      );
      setEditingTask(null);
    } catch (err: any) {
      setError("Failed to update task");
    }
  };

  const handleCancelEdit = () => {
    setEditingTask(null);
    setEditForm({ title: "", description: "" });
  };

  const handleDeleteTask = async (taskId: number) => {
    if (!confirm("Are you sure you want to delete this task?")) return;
    try {
      await api.delete(`/tasks/${taskId}`);
      setTasks(tasks.filter((task) => task.id !== taskId));
    } catch (err: any) {
      setError("Failed to delete task");
    }
  };

  const handleLogout = async () => {
    try {
      await logout();
      dispatch(logoutAction());
      navigate("/login");
    } catch (error) {
      console.error("Logout failed:", error);

      dispatch(logoutAction());
      navigate("/login");
    }
  };

  return (
    <div className="min-h-screen bg-background p-6">
      <div className="max-w-4xl mx-auto space-y-6">
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold">Task Management Dashboard</h1>
            {user && (
              <p className="text-muted-foreground mt-1">
                Welcome, {user.username} ({user.role})
              </p>
            )}
          </div>
          <div className="flex gap-2">
            {user?.role === "admin" && (
              <div className="flex gap-1 mr-2">
                <Button
                  variant={viewMode === "my-tasks" ? "default" : "outline"}
                  size="sm"
                  onClick={() => setViewMode("my-tasks")}
                >
                  My Tasks
                </Button>
                <Button
                  variant={viewMode === "all-tasks" ? "default" : "outline"}
                  size="sm"
                  onClick={() => setViewMode("all-tasks")}
                >
                  All Tasks
                </Button>
              </div>
            )}
            <Button variant="outline" onClick={handleLogout}>
              <LogOut className="w-4 h-4 mr-2" />
              Logout
            </Button>
          </div>
        </div>

        {error && (
          <div className="p-3 text-sm text-destructive-foreground bg-destructive/10 border border-destructive rounded-md">
            {error}
          </div>
        )}

        <Card>
          <CardHeader>
            <CardTitle>Create New Task</CardTitle>
            <CardDescription>Add a new task to your list</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreateTask} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="title">Title</Label>
                <Input
                  id="title"
                  placeholder="Enter task title"
                  value={newTask.title}
                  onChange={(e) =>
                    setNewTask({ ...newTask, title: e.target.value })
                  }
                  required
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="description">Description</Label>
                <Input
                  id="description"
                  placeholder="Enter task description"
                  value={newTask.description}
                  onChange={(e) =>
                    setNewTask({ ...newTask, description: e.target.value })
                  }
                />
              </div>
              <Button type="submit" disabled={loading}>
                {loading ? "Creating..." : "Create Task"}
              </Button>
            </form>
          </CardContent>
        </Card>

        <div className="space-y-4">
          <h2 className="text-2xl font-semibold">
            {viewMode === "all-tasks" ? "All Tasks" : "Your Tasks"} (
            {tasks.length})
          </h2>
          {tasks.length === 0 ? (
            <Card>
              <CardContent className="py-8 text-center text-muted-foreground">
                {viewMode === "all-tasks"
                  ? "No tasks in the system yet."
                  : "No tasks yet. Create your first task above!"}
              </CardContent>
            </Card>
          ) : (
            tasks.map((task) => (
              <Card
                key={task.id}
                className={task.completed ? "opacity-60" : ""}
              >
                <CardContent className="py-4">
                  {editingTask === task.id ? (
                    <div className="space-y-3">
                      <Input
                        value={editForm.title}
                        onChange={(e) =>
                          setEditForm({ ...editForm, title: e.target.value })
                        }
                        placeholder="Task title"
                      />
                      <Input
                        value={editForm.description}
                        onChange={(e) =>
                          setEditForm({
                            ...editForm,
                            description: e.target.value,
                          })
                        }
                        placeholder="Task description"
                      />
                      <div className="flex gap-2">
                        <Button
                          size="sm"
                          onClick={() => handleSaveEdit(task.id)}
                        >
                          <Check className="w-4 h-4 mr-1" />
                          Save
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={handleCancelEdit}
                        >
                          <X className="w-4 h-4 mr-1" />
                          Cancel
                        </Button>
                      </div>
                    </div>
                  ) : (
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h3
                          className={`font-semibold ${task.completed ? "line-through" : ""}`}
                        >
                          {task.title}
                        </h3>
                        <p className="text-sm text-muted-foreground mt-1">
                          {task.description}
                        </p>
                        <div className="flex gap-4 text-xs text-muted-foreground mt-2">
                          <span>
                            Created:{" "}
                            {new Date(task.created_at).toLocaleDateString()}
                          </span>
                          {viewMode === "all-tasks" && (
                            <span className="font-medium">
                              User ID: {task.user_id}
                            </span>
                          )}
                        </div>
                      </div>
                      <div className="flex gap-2">
                        <Button
                          size="sm"
                          variant={task.completed ? "outline" : "default"}
                          onClick={() =>
                            handleToggleComplete(task.id, task.completed)
                          }
                        >
                          {task.completed ? "Undo" : "Complete"}
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => handleStartEdit(task)}
                        >
                          <Pencil className="w-4 h-4" />
                        </Button>
                        <Button
                          size="sm"
                          variant="destructive"
                          onClick={() => handleDeleteTask(task.id)}
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            ))
          )}
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
