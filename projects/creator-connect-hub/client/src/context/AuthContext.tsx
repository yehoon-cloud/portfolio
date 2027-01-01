import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { auth, db } from "@/lib/firebase";
import { User, getAuth, createUserWithEmailAndPassword, signInWithEmailAndPassword, onAuthStateChanged, signOut } from "firebase/auth";
import {doc, setDoc} from "firebase/firestore"; //This is to add user data to database


interface AuthContextValue {
  user: User | null; //Firebase user here
  isLoading: boolean;
  register: (email: string, password: string, first_name: string, last_name: string, phone_number: string) => Promise<void>;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null); // 'user' is the Firebase object
  const [isLoading, setIsLoading] = useState(true); // 'isLoading' prevents the app from getting out of current login session
useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, (firebaseUser) => {
      setUser(firebaseUser); // Updates with user or null
      setIsLoading(false);   // Stop showing the loading spinner
    });

    return () => unsubscribe(); // Safety guard: closes when the app closes
  }, []);

  const login = async (email: string, password: string) => {
    try{
      await signInWithEmailAndPassword(auth, email, password);    }
    catch(error: any){
      console.error("Login Error:", error.code, error.message);
      throw error;
    }
  };

  const register = async (email: string, password: string, first_name: string, last_name: string, phone_number: string) => {
    try{
      const userCredential = await createUserWithEmailAndPassword(auth, email, password);

      const uid = userCredential.user.uid;

      await setDoc(doc(db, "users", uid), {
        first_name,
        last_name,
        email,
        phone_number,
        createdAt: new Date().toISOString()
      });    } catch (error: any) {
    console.error("NOOO... Registration failed:", error.message);
    throw error;
    }
  };

  const logout = () => {
    try{
      signOut(auth);    }
    catch (error: any){
      console.error("Signout failed:", error.message);
      throw error;
    }
  }

  return (
      <AuthContext.Provider value={{ user, isLoading, login, register, logout }}>
        {children} 
      </AuthContext.Provider>
    );
  }
  
  export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider");
  return context;
};