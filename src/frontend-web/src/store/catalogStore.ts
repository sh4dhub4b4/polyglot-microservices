import { create } from 'zustand';
import { api } from '../services/api';

export interface CatalogEntry {
  id: string;
  code: string;
  title: string;
  description: string | null;
  credits: number;
  prerequisites: string[];
  learning_outcomes: string[];
  syllabus: string | null;
}

export interface Semester {
  id: string;
  name: string;
  start_date: string;
  end_date: string;
}

interface CatalogState {
  catalog: CatalogEntry[];
  semesters: Semester[];
  loading: boolean;
  error: string | null;
  loadCatalog: () => Promise<void>;
  loadSemesters: () => Promise<void>;
  createEntry: (body: any) => Promise<any>;
  createSemester: (body: any) => Promise<any>;
  updateEntry: (id: string, body: any) => Promise<void>;
  deleteEntry: (id: string) => Promise<void>;
}

export const useCatalogStore = create<CatalogState>((set, _get) => ({
  catalog: [],
  semesters: [],
  loading: false,
  error: null,

  loadCatalog: async () => {
    set({ loading: true, error: null });
    try {
      const catalog = await api.listCatalog();
      set({ catalog, loading: false });
    } catch (err: any) {
      set({ error: err.message, loading: false });
    }
  },

  loadSemesters: async () => {
    set({ loading: true, error: null });
    try {
      const semesters = await api.listSemesters();
      set({ semesters, loading: false });
    } catch (err: any) {
      set({ error: err.message, loading: false });
    }
  },

  createEntry: async (body: any) => {
    const entry = await api.createCatalogEntry(body);
    set((state) => ({ catalog: [...state.catalog, entry] }));
    return entry;
  },

  createSemester: async (body: any) => {
    const sem = await api.createSemester(body);
    set((state) => ({ semesters: [...state.semesters, sem] }));
    return sem;
  },

  updateEntry: async (id: string, body: any) => {
    await api.updateCatalogEntry(id, body);
    set((state) => ({
      catalog: state.catalog.map((e) =>
        e.id === id ? { ...e, ...body } : e
      ),
    }));
  },

  deleteEntry: async (id: string) => {
    await api.deleteCatalogEntry(id);
    set((state) => ({
      catalog: state.catalog.filter((e) => e.id !== id),
    }));
  },
}));
