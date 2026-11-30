// Types for scene.js (the shared camera module; plain JS so both renderers can import it).
export type Mat3 = number[];
export type Pose = {C: number[]; R: Mat3};
export type SceneObject = {id: string; kind: string; P: number[]; euler: number[]; photo?: string; R: Mat3};
export type TextLayer = {key: string; rect: number[]};
export type Sample = {
  cam: Pose;
  objs: {id: string; layers: Record<string, number[]>; depth: number; visible: boolean}[];
  order: string[];
};

export const FOCAL: number;
export const CAM: {swoop: {starts: number[]; len: number}};
export const POLAROID: {window: number[]; photo: number[]; frame: number[]; clover: number[]};
export const CARD: {rect: number[]; radius: number};
export const OBJECTS: SceneObject[];
export function cameraAt(f: number): Pose;
export function project(cam: Pose, obj: SceneObject, p: number[]): number[];
export function sampleAt(f: number, textLayers?: Record<string, TextLayer[]>): Sample;
export function css(m: number[]): string;
