/**
 * File: frontend/my-app/src/contexts/AuthContext.tsx
 * Deskripsi: Context untuk mengelola status autentikasi pengguna.
 */
import React, { createContext, useContext, useState, useEffect } from "react";

interface AuthContextType {
    isAuthenticated: boolean;
    token: string | null;
    login: (token: string) => void;
    logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
    const [isAuthenticated, setIsAuthenticated] = useState<boolean>(false);
    const [token, setToken] = useState<string | null>(null); // Disimpan untuk kompatibilitas, tetapi tidak digunakan untuk pemeriksaan autentikasi
    const [isLoading, setIsLoading] = useState<boolean>(true);

    useEffect(() => {
        const checkAuth = async () => {
            try {
                const response = await fetch("/api/me", { credentials: "include" });
                if (response.ok) {
                    setIsAuthenticated(true);
                } else {
                    setIsAuthenticated(false);
                }
            } catch (error) {
                setIsAuthenticated(false);
            } finally {
                setIsLoading(false);
            }
        };
        checkAuth();
    }, []);

    const login = (newToken: string) => {
        // Cookie diatur oleh backend, cukup perbarui state
        setIsAuthenticated(true);
        setToken(newToken);
    };

    const logout = async () => {
        try {
            await fetch("/api/logout", {
                method: "POST",
                credentials: "include"
            });
        } catch (error) {
            console.error("Logout gagal", error);
        }
        setIsAuthenticated(false);
        setToken(null);
    };

    if (isLoading) {
        return <div>Memuat...</div>; // Atau spinner loading yang sesuai
    }

    return (
        <AuthContext.Provider value={{ isAuthenticated, token, login, logout }}>
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth() {
    const context = useContext(AuthContext);
    if (context === undefined) {
        throw new Error("useAuth must be used within an AuthProvider");
    }
    return context;
}
