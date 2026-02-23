import { createClient } from '@supabase/supabase-js';
import { Tool } from '@/types/database';

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || '';
const supabasePublishableKey = process.env.NEXT_PUBLIC_SUPABASE_PUBLIC_KEY || '';

// Initialize client only if credentials exist
export const supabase = (supabaseUrl && supabasePublishableKey) 
  ? createClient(supabaseUrl, supabasePublishableKey)
  : null;

/**
 * Service to fetch tools from Supabase 'resources' table.
 */
export async function getTools(): Promise<Tool[]> {
  if (supabase) {
    const { data, error } = await supabase
      .from('resources')
      .select('*')
      .order('created_at', { ascending: false });

    if (!error && data) return data as Tool[];
    console.error('Supabase Error:', error);
  }

  return [];
}
