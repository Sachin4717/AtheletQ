export interface JointScore {
  score: number;
  max: number;
}

export interface InjuryRisk {
    level: 'Low' | 'Medium' | 'High';
    details: string;
    risks: string[]; // Specific injury risks detected
}

export interface TrainingPlan {
    schedule: string[];
    diet: string[];
}

export interface UserFitnessData {
  age: number;
  height: number; // in cm
  weight: number; // in kg
  gender: 'male' | 'female' | 'other';
  stamina: 'low' | 'medium' | 'high';
  previousInjuries: string;
  sportExperience: 'beginner' | 'intermediate' | 'advanced';
  sport: string;
}

export interface AnalysisResult {
  totalScore: number;
  fitnessPotential: number;
  jointScores: {
    shoulder: JointScore;
    elbow: JointScore;
    hip: JointScore;
    spine: JointScore;
  };
  feedback: string[];
  injuryRisk: InjuryRisk,
  trainingPlan: TrainingPlan,
  referenceVideoUrls: string[];
  selectedReferenceVideo: string; // The specific reference video for this sport
  detectedMovementErrors: string[]; // Specific incorrect movements detected
}

export interface ProgressData {
  date: string;
  total_score: number;
  shoulder_score: number;
  elbow_score: number;
  hip_score: number;
  spine_score: number;
}

export type Sport = 
  | 'Basketball' 
  | 'Soccer' 
  | 'Tennis' 
  | 'Baseball' 
  | 'Volleyball' 
  | 'Swimming' 
  | 'Running' 
  | 'Cycling'
  | 'Cricket';