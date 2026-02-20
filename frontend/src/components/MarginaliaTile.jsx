import React from 'react';
import { motion as Motion } from 'framer-motion';
import { ExternalLink, Tag } from 'lucide-react';

// convert shelfmark (e.g. "add_42130") or ark id to correct source url
const buildSourceUrl = (msId, folio) => {
    if (!msId) return '#';

    // luttrell psalter (add_42130) - deep link to specific folio in bl viewer
    if (msId === 'Add_42130') {
        const folioStr = folio || 'f1r';
        return `https://www.bl.uk/manuscripts/Viewer.aspx?ref=Add%20MS%2042130_${folioStr}`;
    }

    // macclesfield psalter (b29009194) - fitzmuseum stable discover page
    if (msId === 'b29009194') {
        return 'https://fitzmuseum.cam.ac.uk/illuminated/manuscript/discover/the-macclesfield-psalter';
    }

    // default institutional mappings
    const mappings = {
        'Add_42130': 'https://www.bl.uk/manuscripts/Viewer.aspx?ref=add_ms_42130',
        'Royal_2_B_VII': 'https://www.bl.uk/manuscripts/Viewer.aspx?ref=royal_ms_2_b_vii',
    };
    return mappings[msId] || `https://www.bl.uk/manuscripts/Viewer.aspx?ref=${msId.toLowerCase()}`;
};

const MarginaliaTile = ({ item, index }) => {
    const [hasError, setHasError] = React.useState(false);

    // map item fields to display values
    const imageUrl = item.image_url || item.crop_path || null;
    const motif = item.motif_type || 'unknown';
    const title = item.title || 'Unknown Manuscript';
    const folio = item.folio_number || item.folio || 'f1r';
    const confidence = item.class_conf ? `${Math.round(item.class_conf * 100)}%` : null;
    const origin = item.origin_place || '';
    const dateRange = item.date_min && item.date_max ? `${item.date_min}–${item.date_max}` : '';
    const sourceUrl = buildSourceUrl(item.ms_id, folio);

    return (
        <Motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5, delay: index * 0.05 }}
            whileHover={{ y: -4 }}
            className="vellum-card group relative aspect-[4/5] overflow-hidden bg-charcoal-dark border border-bronze/10"
        >
            {/* crop image */}
            <div className="absolute inset-0 z-0">
                {!hasError && imageUrl ? (
                    <Motion.img
                        whileHover={{ scale: 1.15 }}
                        transition={{ duration: 0.8, ease: "easeOut" }}
                        src={imageUrl}
                        alt={`${motif} from ${title}`}
                        className="w-full h-full object-cover opacity-90 group-hover:opacity-100 transition-opacity"
                        onError={() => setHasError(true)}
                    />
                ) : (
                    <div className="w-full h-full flex flex-col items-center justify-center bg-charcoal p-6 text-center">
                        <span className="text-bronze/20 text-4xl mb-2 font-serif italic">✦</span>
                        <span className="text-[10px] uppercase tracking-widest text-bronze/40 mb-1">Reconstructed Fragment</span>
                        <span className="text-[11px] text-vellum/30 italic font-serif truncate w-full">{motif}</span>
                    </div>
                )}
                {/* vignette */}
                <div className="absolute inset-0 bg-gradient-to-t from-charcoal via-transparent to-transparent opacity-80" />
            </div>

            {/* content overlay */}
            <div className="absolute inset-x-0 bottom-0 p-5 z-10 transform translate-y-2 group-hover:translate-y-0 transition-transform duration-500">
                <div className="flex items-center gap-2 mb-2">
                    <span className="px-2 py-0.5 border border-bronze/30 bg-bronze/10 text-[10px] uppercase font-bold text-bronze tracking-wider rounded-full">
                        {motif.replace('_', ' ')}
                    </span>
                    {confidence && (
                        <span className="text-[10px] text-vellum/40 font-mono">{confidence}</span>
                    )}
                </div>

                <h3 className="text-lg font-serif mb-1 group-hover:text-vellum-paper transition-colors truncate">
                    {title}
                </h3>

                <div className="flex items-center justify-between text-[11px] text-vellum/50">
                    <span className="font-medium italic">
                        {folio}{origin ? ` · ${origin}` : ''}{dateRange ? ` · ${dateRange}` : ''}
                    </span>
                    <div className="flex items-center gap-3 opacity-0 group-hover:opacity-100 transition-opacity">
                        <a
                            href={sourceUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="hover:text-bronze transition-colors flex items-center gap-1"
                        >
                            <Tag className="w-3 h-3" /> Source
                        </a>
                        <a
                            href={imageUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="hover:text-bronze transition-colors flex items-center gap-1"
                        >
                            <ExternalLink className="w-3 h-3" /> View
                        </a>
                    </div>
                </div>
            </div>

            {/* Hover Border Glow */}
            <div className="absolute inset-0 border-2 border-bronze/0 group-hover:border-bronze/20 transition-all pointer-events-none" />
        </Motion.div>
    );
};

export default MarginaliaTile;
