import React, { useMemo, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { motion as Motion } from 'framer-motion';

// Auto-fit map bounds to show all markers
const FitBounds = ({ manuscripts }) => {
    const map = useMap();
    useEffect(() => {
        if (manuscripts.length > 0) {
            const bounds = L.latLngBounds(
                manuscripts.map(ms => [ms.lat, ms.lon])
            );
            map.fitBounds(bounds, { padding: [50, 50], maxZoom: 8 });
        }
    }, [manuscripts, map]);
    return null;
};

// Fix for leaflet marker icons in React
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

let DefaultIcon = L.icon({
    iconUrl: icon,
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41]
});

L.Marker.prototype.options.icon = DefaultIcon;

const MapCanvas = ({ manuscripts = [], marginalia = [], filter = 'all' }) => {
    const center = [52.0, -0.5]; // UK center

    // Filter manuscripts based on which ones have marginalia matching the current filter
    const visibleManuscripts = useMemo(() => {
        if (filter === 'all') return manuscripts.filter(ms => ms.lat != null && ms.lon != null);

        // Get manuscript IDs that have marginalia matching the filter
        const msIdsWithMotif = new Set(
            marginalia
                .filter(m => m.motif_type === filter)
                .map(m => m.ms_id)
        );

        return manuscripts
            .filter(ms => ms.lat != null && ms.lon != null)
            .filter(ms => msIdsWithMotif.has(ms.ark_id));
    }, [manuscripts, marginalia, filter]);

    // Count marginalia per manuscript for display
    const margCounts = useMemo(() => {
        const counts = {};
        for (const m of marginalia) {
            counts[m.ms_id] = (counts[m.ms_id] || 0) + 1;
        }
        return counts;
    }, [marginalia]);

    return (
        <Motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="w-full h-[600px] border border-bronze/20 vellum-card overflow-hidden"
        >
            <MapContainer
                center={center}
                zoom={6}
                scrollWheelZoom={false}
                className="w-full h-full"
            >
                <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />

                <FitBounds manuscripts={visibleManuscripts} />

                {visibleManuscripts.map((ms) => (
                    <Marker
                        key={ms.ark_id || ms.id}
                        position={[ms.lat, ms.lon]}
                    >
                        <Popup className="manuscript-popup">
                            <div className="p-2">
                                <h3 className="text-sm font-serif font-bold text-bronze">{ms.title}</h3>
                                <p className="text-[10px] text-charcoal/70 uppercase tracking-wider">{ms.origin_place}</p>
                                <div className="h-px bg-bronze/20 my-2" />
                                <p className="text-xs italic text-charcoal/80">
                                    {margCounts[ms.ark_id] || 0} fragments detected
                                </p>
                                <p className="text-[10px] text-charcoal/60">
                                    {ms.date_min}–{ms.date_max}
                                </p>
                            </div>
                        </Popup>
                    </Marker>
                ))}
            </MapContainer>

            {/* Legend / Overlay */}
            <div className="absolute top-4 right-4 z-[1000] bg-charcoal/90 border border-bronze/30 p-4 backdrop-blur-sm shadow-2xl">
                <h4 className="text-xs uppercase tracking-widest text-bronze font-bold mb-2">Geographic Distribution</h4>
                <div className="space-y-2">
                    <div className="flex items-center gap-2 text-[10px] text-vellum/60">
                        <span className="w-2 h-2 rounded-full bg-bronze" />
                        <span>Manuscript Origin</span>
                    </div>
                    <div className="text-[9px] text-vellum/40 italic max-w-[150px]">
                        Markers represent manuscript origins. Multiple fragments may belong to a single manuscript.
                    </div>
                </div>
            </div>
        </Motion.div>
    );
};

export default MapCanvas;
