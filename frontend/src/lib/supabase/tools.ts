import { createClient } from '@supabase/supabase-js';
import { Tool } from '@/types/database';

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || '';
const supabasePublishableKey = process.env.NEXT_PUBLIC_SUPABASE_PUBLIC_KEY || '';

// Initialize client only if credentials exist
export const supabase = (supabaseUrl && supabasePublishableKey)
  ? createClient(supabaseUrl, supabasePublishableKey)
  : null;

export const PAGE_SIZE = 30;

/**
 * Service to fetch tools from Supabase 'resources' table with pagination.
 */
export async function getTools(from = 0, to = PAGE_SIZE - 1): Promise<{ data: Tool[], count: number }> {
  if (supabase) {
    const { data, error, count } = await supabase
      .from('resources')
      .select('*', { count: 'exact' })
      .order('created_at', { ascending: false })
      .range(from, to);

    if (!error && data) return { data: data as Tool[], count: count ?? 0 };
    console.error('Supabase Error:', error);
  }

  return { data: [], count: 0 };
}
