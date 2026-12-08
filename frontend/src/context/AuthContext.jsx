import { createContext, useContext, useEffect, useState } from "react";
import { TOKEN_STORAGE_KEY } from "../api/client";
import {
  fetchStudentProfile,
  loginStudent,
  registerStudent,
} from "../api/auth";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() =>
    localStorage.getItem(TOKEN_STORAGE_KEY)
  );
  const [student, setStudent] = useState(null);
  const [loading, setLoading] = useState(Boolean(token));

  useEffect(() => {
    let active = true;
    if (!token) {
      setStudent(null);
      setLoading(false);
      return () => {
        active = false;
      };
    }

    setLoading(true);
    fetchStudentProfile()
      .then((profile) => {
        if (active) setStudent(profile);
      })
      .catch(() => {
        if (!active) return;
        localStorage.removeItem(TOKEN_STORAGE_KEY);
        setToken(null);
        setStudent(null);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [token]);

  const persistAuth = (authData) => {
    localStorage.setItem(TOKEN_STORAGE_KEY, authData.access_token);
    setToken(authData.access_token);
    setStudent(authData.student);
    return authData.student;
  };

  const login = async (credentials) => {
    const authData = await loginStudent(credentials);
    return persistAuth(authData);
  };

  const register = async (payload) => {
    const authData = await registerStudent(payload);
    return persistAuth(authData);
  };

  const logout = () => {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    setToken(null);
    setStudent(null);
  };

  return (
    <AuthContext.Provider
      value={{
        token,
        student,
        loading,
        isAuthenticated: Boolean(token && student),
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return ctx;
}
