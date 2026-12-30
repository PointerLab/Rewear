import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';
import defaultProfilePicture from '../assets/pp.jpg';
import { API_BASE_URL } from './config';

const PLACEHOLDER_IMAGE = `data:image/svg+xml,${encodeURIComponent(
  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">' +
    '<rect width="400" height="400" fill="#F9F4EC"/>' +
    '<text x="200" y="208" text-anchor="middle" font-family="sans-serif" font-size="22" fill="#5D3E2F">No photo</text>' +
    '</svg>',
)}`;

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** Resolve paths such as `/media/a.jpg` against the API host; absolute URLs pass through. */
function resolveMediaUrl(url: string): string {
  return new URL(url.trim(), new URL(API_BASE_URL, window.location.origin)).href;
}

export function getImageUrl(image?: string | null): string {
  return image?.trim() ? resolveMediaUrl(image) : PLACEHOLDER_IMAGE;
}

export function getProfilePictureUrl(url?: string | null): string {
  return url?.trim() ? resolveMediaUrl(url) : defaultProfilePicture;
}

export function getErrorMessage(error: unknown, fallback: string): string {
  return error instanceof Error && error.message ? error.message : fallback;
}
