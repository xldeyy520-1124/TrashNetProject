"""Bilingual TrashNet profiles and lookup keywords."""

# Each profile describes the name, materials, uses, recovery, and handling.
GUIDE = {
    "cardboard": (
        "纸板", "主要由木材或回收纸浆制成，含有纤维素。瓦楞纸板通常由平整的面纸夹着波浪形的芯纸黏合而成。",
        "有一定刚性而且重量较轻，常用来制作快递箱、搬家纸箱、商品外盒和纸质缓冲隔板。",
        "干净、干燥的纸板可打成纸浆，制成新的箱板纸、瓦楞芯纸或模塑纸托。油污、食物残渣和难分离的覆膜会影响纸浆质量，部分回收设施因此不接收这类纸板。",
        "压扁纸箱，取出填充物，按当地要求处理胶带和污染纸板。",
    ),
    "glass": (
        "玻璃", "常见玻璃瓶罐主要由石英砂、纯碱和石灰石等原料熔制而成。",
        "瓶罐玻璃经常用于包装饮料、果酱和调味品。它能够做成透明或着色的容器。",
        "回收的瓶罐经分色、清理和破碎后，可制成碎玻璃作为熔炉原料，重新生产玻璃瓶罐。杂质过多会影响熔制和成品质量，实际接收范围取决于当地工艺。",
        "清空瓶罐，按当地指引处理瓶盖和碎玻璃，并注意防刺伤。",
    ),
    "metal": (
        "金属", "饮料罐通常使用铝合金，食品罐也常用镀锡钢板；具体材料可看包装标识。",
        "金属有较好的强度和阻隔性能，常见于饮料罐、罐头盒和瓶盖等包装。",
        "分类后，铝和钢可分别熔炼。再生铝可用于生产罐材或其他铝合金制品，再生钢可用于生产钢板等产品。残液、涂层和混杂材料会增加处理难度。",
        "先清空容器，留意锋利边缘。带压罐按专门指引处理。",
    ),
    "paper": (
        "纸张", "纸张以木浆或回收纸浆中的纤维素为主，部分产品会加入填料、油墨或表面涂层。",
        "常见用途包括报纸、办公打印纸、纸质信封和购物纸袋。",
        "回收纸可经碎浆、筛选和按需脱墨，制成再生纸、包装纸或纸板。沾满油污、食物或胶黏剂的纸会污染纸浆，难以分离的复合涂层也会限制回收。",
        "保持纸张干燥，把洁净纸和受污染的纸分开，并查看当地接收要求。",
    ),
    "plastic": (
        "塑料", "塑料由聚合物制成。常见包装材质有 PET（聚对苯二甲酸乙二醇酯）、HDPE（高密度聚乙烯）和 PP（聚丙烯）。",
        "PET 常用于饮料瓶，HDPE 常见于部分清洁用品瓶，PP 可用于餐盒、瓶盖等。具体材质请以产品标识为准。",
        "可回收塑料通常按树脂类型分选、清洗和破碎，再制成再生片料或颗粒，用于纤维、包装或其他塑料制品。多层复合、污染严重或当地缺乏处理渠道的塑料较难回收。",
        "清空包装，查看材质标识和当地接收范围。",
    ),
    "trash": (
        "其他垃圾（模型类别）", "这一类没有固定材质，可能含纸纤维、塑料、纺织纤维或多种混合材料。",
        "数据集将部分无法归入前五类的废弃物收在这一类，例如一些受到污染的小件物品。",
        "油污、卫生污染、材料难分离或物品太小难以分选，都可能使常规材料回收不可行。可否回收取决于实物和当地处理设施，模型标签无法决定最终去向。",
        "先确认物品是否需要单独收集，再查询当地投放要求。",
    ),
}

EN_GUIDE = {
    "cardboard": (
        "Cardboard", "Cardboard is mainly cellulose fiber from wood pulp or recovered paper. Corrugated board usually has a wavy paper layer glued between flat liners.",
        "Its lightweight rigidity makes it useful for shipping boxes, retail cartons, moving boxes, and protective dividers.",
        "Clean, dry cardboard can be pulped into new linerboard, corrugated paper, or molded trays. Grease, food residue, and hard-to-separate laminates can reduce pulp quality and limit acceptance.",
        "Flatten boxes, remove packing material, and check local guidance on tape and contaminated board.",
    ),
    "glass": (
        "Glass", "Most container glass is made by melting silica sand, soda ash, and limestone.",
        "Clear or colored glass is commonly used for beverage bottles, jam jars, and condiment containers.",
        "Collected bottles and jars can be sorted by color, cleaned, and crushed into cullet for making new glass containers. Impurities affect melting and product quality, and acceptance depends on local facilities.",
        "Empty containers, follow local guidance on caps and broken glass, and handle sharp pieces carefully.",
    ),
    "metal": (
        "Metal", "Drink cans commonly use aluminum alloys, while food cans often use tin-coated steel. Check the packaging for the material.",
        "Metal provides strength and a protective barrier for beverage cans, food tins, and some lids.",
        "Aluminum and steel can be sorted and remelted separately. Recovered aluminum can become can stock or other alloy products, and recovered steel can become sheet or other steel products. Residue and mixed materials make processing harder.",
        "Empty containers, watch for sharp edges, and check separate guidance for pressurized cans.",
    ),
    "paper": (
        "Paper", "Paper consists mainly of cellulose fibers from wood pulp or recovered paper, sometimes with fillers, inks, or surface coatings.",
        "Common uses include newspapers, office paper, envelopes, and shopping bags.",
        "Recovered paper can be pulped, screened, and deinked where needed to make recycled paper, packaging stock, or board. Grease, food, and adhesives can contaminate the pulp, and some coatings are hard to separate.",
        "Keep paper dry, separate clean paper from contaminated paper, and check what your local service accepts.",
    ),
    "plastic": (
        "Plastic", "Plastics are polymers. Common packaging resins include PET (polyethylene terephthalate), HDPE (high-density polyethylene), and PP (polypropylene).",
        "PET is often used for drink bottles, HDPE for some cleaning-product bottles, and PP for tubs and lids. Check the item to identify its resin.",
        "Accepted plastics are usually sorted by resin, washed, and shredded into flakes or processed into pellets for fiber, packaging, or other products. Multilayer items, heavy contamination, and limited local processing can make recycling difficult.",
        "Empty the packaging, check its material mark, and check what your local service accepts.",
    ),
    "trash": (
        "Other waste (model category)", "This group has no fixed material. Items may contain paper fibers, plastic, textiles, or a combination.",
        "TrashNet uses it for some discarded items outside the other five groups, including some small or soiled items.",
        "Grease, hygiene contamination, hard-to-separate materials, and items too small to sort can prevent recovery through conventional recycling. Recyclability depends on the item and local facilities.",
        "Check whether the item requires separate collection, then follow local disposal guidance.",
    ),
}

ALIASES = {
    "cardboard": ("瓦楞", "纸板", "纸箱", "快递箱", "cardboard"),
    "glass": ("玻璃", "glass"),
    "metal": ("易拉罐", "铝罐", "铁罐", "钢罐", "金属", "metal", "aluminum", "steel"),
    "paper": ("报纸", "打印纸", "办公纸", "纸张", "paper"),
    "plastic": ("塑料", "plastic", "pet", "hdpe", "pp"),
    "trash": ("烟头", "湿纸巾", "cigarette butt"),
}

SPECIAL = ("电池", "灯泡", "灯管", "药品", "厨余", "电子", "喷雾罐", "battery", "batteries",
           "light bulb", "medicine", "food waste", "electronics", "aerosol")
COMPOSITE = ("复合", "铝塑", "纸杯", "覆膜", "牛奶盒", "饮料盒", "薯片袋",
             "tetra pak", "paper cup", "chip bag", "composite")

HOME_ZH = """## 为什么要做垃圾分类

生活垃圾每天都在产生。混合垃圾需要经过收集、运输和末端处理，处理成本随方式和地区而异。如果垃圾被随意堆放或简易填埋，可能产生臭气，渗滤液也可能污染土壤和地下水。源头分类可以让可回收材料、易腐垃圾和需要单独处理的废弃物进入各自的处理流程。

## 分类的意义与好处

分类投放是后续分类收运、回收利用和末端处理的基础。这些环节相互衔接，才能让分出来的材料真正得到利用。居民、社区和收运处理单位共同参与，有助于改善生活环境。

- **减少占地**｜把可回收材料和可单独处理的厨余分出来，可以减少送往填埋场的混合垃圾。
- **减少污染**｜把废荧光灯管、含汞温度计等需要单独处理的废弃物分开收集，可以降低有害物质进入环境的风险。
- **节约资源**｜废纸可再制成纸浆，塑料瓶可加工成再生塑料，废钢和废铝可重新熔炼，从而减少对新原料的需求。

## 生活垃圾的常见种类

- **可回收物**｜常见例子有洁净干燥的报纸和纸箱、符合回收要求的塑料瓶、玻璃瓶罐、金属罐，以及部分旧衣物。是否接收取决于材质、污染程度和当地回收渠道。
- **厨余垃圾**｜常见例子有剩饭剩菜、菜叶、果皮等易腐有机废物。在具备条件的设施中，可通过堆肥或厌氧消化进行处理。
- **有害垃圾**｜废荧光灯管、含汞温度计、部分废电池和过期药品等通常需要单独收集。请按当地指引投放。
- **其他垃圾**｜常见例子有用过的纸巾、尘土和难以回收的污染包装。这些废弃物进入当地的其他垃圾处理流程。

"""

HOME_EN = """## Why sort household waste?

Households generate waste every day. Mixed waste requires collection, transport, and treatment, and costs vary by place and method. Uncontrolled dumping can create odors and produce leachate that contaminates soil or groundwater. Sorting at the source helps send recyclables, organic waste, and items requiring special handling to appropriate facilities.

## How sorting helps

Sorting at home supports separate collection, transport, recycling, and treatment. These steps work together when residents, communities, and waste services each do their part.

- **Preserve landfill space.** Separating recyclables and food scraps can reduce the amount of mixed waste sent to landfill.
- **Reduce pollution.** Collecting items such as fluorescent tubes and mercury thermometers separately reduces the risk of releasing harmful substances.
- **Conserve resources.** Recovered paper can become pulp, plastic bottles can become recycled plastic, and scrap steel and aluminum can be remelted, reducing demand for new raw materials.

## Common household waste categories

- **Recyclables.** Clean, dry newspapers and boxes, accepted plastic bottles, glass containers, metal cans, and some used textiles are common examples. Acceptance depends on material, contamination, and local services.
- **Food waste.** Leftovers, vegetable scraps, and fruit peels are common examples. Suitable facilities can treat them through composting or anaerobic digestion.
- **Hazardous waste.** Fluorescent tubes, mercury thermometers, some batteries, and expired medicines may require separate collection. Follow local guidance.
- **Residual waste.** Used tissues, dust, and heavily soiled packaging generally enter the local residual waste stream.

"""
