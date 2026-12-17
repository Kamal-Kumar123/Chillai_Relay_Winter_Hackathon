import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Vite-friendly default marker icons
const markerIcon = L.icon({
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

type Centre = {
  organisation_id: string;
  name: string;
  location_name?: string;
  latitude?: number;
  longitude?: number;
  type?: string;
};

export default function CentresMap({
  centres,
  stockByLocation,
}: {
  centres: Centre[];
  stockByLocation?: Record<string, number>;
}) {
  const points = centres.filter(
    (c) => typeof c.latitude === 'number' && typeof c.longitude === 'number' && (c.latitude !== 0 || c.longitude !== 0),
  );

  if (points.length === 0) {
    return (
      <p className="text-sm text-gray-500 py-6 text-center">
        No centre coordinates yet — restart backend to seed Kashmir collection points.
      </p>
    );
  }

  const centerLat = points.reduce((s, p) => s + (p.latitude || 0), 0) / points.length;
  const centerLng = points.reduce((s, p) => s + (p.longitude || 0), 0) / points.length;

  return (
    <div className="h-64 md:h-80 rounded-xl overflow-hidden border border-gray-700">
      <MapContainer
        center={[centerLat, centerLng]}
        zoom={8}
        className="h-full w-full"
        scrollWheelZoom={false}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {points.map((c) => {
          const loc = c.location_name || c.name;
          const stock = stockByLocation?.[loc] ?? stockByLocation?.[c.name];
          return (
            <Marker
              key={c.organisation_id}
              position={[c.latitude!, c.longitude!]}
              icon={markerIcon}
            >
              <Popup>
                <div className="text-sm">
                  <p className="font-semibold">{c.name}</p>
                  <p className="text-gray-600">{c.location_name}</p>
                  {typeof stock === 'number' && (
                    <p className="mt-1">Available stock: <strong>{stock}</strong></p>
                  )}
                </div>
              </Popup>
            </Marker>
          );
        })}
      </MapContainer>
    </div>
  );
}
