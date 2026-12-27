/**
 * Video Storage Service
 * Manages recorded videos with proper organization and metadata
 */

export interface VideoRecord {
  id: number;
  fileName: string;
  timestamp: number;
  date: string;
  base64: string;
  size: number;
  duration: number;
  type: string;
  status: 'stored' | 'analyzed' | 'archived';
  sport?: string;
  analysisScore?: number;
}

const STORAGE_KEY = 'athleteq_recordings';
const LATEST_KEY = 'athleteq_latest_recording';
const MAX_RECORDINGS = 10;

/**
 * Get all stored video recordings
 */
export const getAllRecordings = (): VideoRecord[] => {
  try {
    const recordings = localStorage.getItem(STORAGE_KEY);
    return recordings ? JSON.parse(recordings) : [];
  } catch (error) {
    console.error('Error retrieving recordings:', error);
    return [];
  }
};

/**
 * Get the latest recorded video
 */
export const getLatestRecording = (): VideoRecord | null => {
  try {
    const latest = localStorage.getItem(LATEST_KEY);
    return latest ? JSON.parse(latest) : null;
  } catch (error) {
    console.error('Error retrieving latest recording:', error);
    return null;
  }
};

/**
 * Get a specific recording by ID
 */
export const getRecordingById = (id: number): VideoRecord | null => {
  const recordings = getAllRecordings();
  return recordings.find(r => r.id === id) || null;
};

/**
 * Update recording metadata (e.g., after analysis)
 */
export const updateRecording = (id: number, updates: Partial<VideoRecord>): void => {
  try {
    const recordings = getAllRecordings();
    const index = recordings.findIndex(r => r.id === id);
    
    if (index !== -1) {
      recordings[index] = { ...recordings[index], ...updates };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(recordings));
      
      // Update latest if it's the same recording
      const latest = getLatestRecording();
      if (latest && latest.id === id) {
        localStorage.setItem(LATEST_KEY, JSON.stringify(recordings[index]));
      }
    }
  } catch (error) {
    console.error('Error updating recording:', error);
  }
};

/**
 * Delete a recording by ID
 */
export const deleteRecording = (id: number): void => {
  try {
    const recordings = getAllRecordings();
    const filtered = recordings.filter(r => r.id !== id);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(filtered));
    
    // Clear latest if it was deleted
    const latest = getLatestRecording();
    if (latest && latest.id === id) {
      localStorage.removeItem(LATEST_KEY);
    }
  } catch (error) {
    console.error('Error deleting recording:', error);
  }
};

/**
 * Clear all recordings (useful for cleanup)
 */
export const clearAllRecordings = (): void => {
  try {
    localStorage.removeItem(STORAGE_KEY);
    localStorage.removeItem(LATEST_KEY);
  } catch (error) {
    console.error('Error clearing recordings:', error);
  }
};

/**
 * Get storage usage statistics
 */
export const getStorageStats = () => {
  const recordings = getAllRecordings();
  const totalSize = recordings.reduce((sum, r) => sum + r.size, 0);
  
  return {
    count: recordings.length,
    totalSizeMB: (totalSize / 1024 / 1024).toFixed(2),
    recordings: recordings.map(r => ({
      id: r.id,
      fileName: r.fileName,
      date: r.date,
      sizeMB: (r.size / 1024 / 1024).toFixed(2),
      duration: r.duration,
      sport: r.sport,
      status: r.status
    }))
  };
};

/**
 * Export recording as downloadable file
 */
export const downloadRecording = (id: number): void => {
  const recording = getRecordingById(id);
  if (!recording) {
    console.error('Recording not found');
    return;
  }

  try {
    // Convert base64 to blob
    const byteCharacters = atob(recording.base64.split(',')[1]);
    const byteNumbers = new Array(byteCharacters.length);
    for (let i = 0; i < byteCharacters.length; i++) {
      byteNumbers[i] = byteCharacters.charCodeAt(i);
    }
    const byteArray = new Uint8Array(byteNumbers);
    const blob = new Blob([byteArray], { type: recording.type });

    // Create download link
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = recording.fileName;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  } catch (error) {
    console.error('Error downloading recording:', error);
  }
};
