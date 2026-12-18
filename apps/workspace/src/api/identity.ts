export type Identity = {
  id: string
  organization_id: string
  organization_type: 'EXPORTER' | 'BUYER'
  display_name: string
}

export function decodeIdentity(value: unknown): Identity {
  if (!value || typeof value !== 'object' || Array.isArray(value)) {
    throw new Error('Invalid identity response')
  }
  const {id, organization_id, organization_type, display_name} = value as Record<string, unknown>
  if (typeof id !== 'string' || !id.trim() ||
      typeof organization_id !== 'string' || !organization_id.trim() ||
      typeof display_name !== 'string' || !display_name.trim() ||
      (organization_type !== 'EXPORTER' && organization_type !== 'BUYER')) {
    throw new Error('Invalid identity response')
  }
  return {id, organization_id, organization_type, display_name}
}
