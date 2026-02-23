import { createClient } from '@supabase/supabase-js';
import { Tool } from '@/types/database';

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || '';
const supabasePublishableKey = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY || '';

// Initialize client only if credentials exist
export const supabase = (supabaseUrl && supabasePublishableKey) 
  ? createClient(supabaseUrl, supabasePublishableKey)
  : null;

/**
 * Service to fetch tools from Supabase 'resources' table.
 * Returns an empty array if Supabase is not configured or on error.
 */
export async function getTools(): Promise<Tool[]> {
  if (!supabase) {
    console.warn('--- SYSTEM_SIGNAL: SUPABASE_OFFLINE // MISSING_ENV_VARS ---');
    return [];
  }

  const { data, error } = await supabase
    .from('resources')
    .select('*')
    .order('created_at', { ascending: false });

  if (error) {
    console.error('Supabase Error:', error.message);
    return [];
  }

  return (data as Tool[]) || [];
}
