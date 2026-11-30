import data from '../../data/public.json';

export function GET() {
  return Response.json({ code: import.meta.env.PUBLIC_BUILD_REVISION, data: data.revision });
}
