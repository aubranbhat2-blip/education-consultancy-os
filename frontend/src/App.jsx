import { useState } from "react";
import { api } from "./api/client";
import Dashboard from "./components/Dashboard";
import LoginPage from "./components/LoginPage";

function getSavedUser() {
  try {
    return JSON.parse(localStorage.getItem("eco_user"));
  } catch {
    return null;
  }
}

export default function App() {
  const [user, setUser] = useState(getSavedUser);

  if (!user) {
    return <LoginPage onLogin={setUser} />;
  }

  return (
    <Dashboard
      user={user}
      onLogout={() => {
        api.logout();
        setUser(null);
      }}
    />
  );
}
